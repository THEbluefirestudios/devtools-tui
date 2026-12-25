import os
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path


# the backbone of it all, it is the humble template run command that wraps subprocess.run
def run(*command, folder=None):
    result = subprocess.run(command, cwd=folder, capture_output=True, text=True, errors="replace")
    return result.stdout, result.stderr, result.returncode


def stream(*command, folder=None): #another template cmd, streams using yield, for cmds that dont "end" like servers or logs
    process = subprocess.Popen(command, cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    try:
        yield from process.stdout #type: ignore
    finally:
        process.terminate()


def install_dependencies():
    packages = {
        "adb": "Google.PlatformTools",
        "scrcpy": "Genymobile.scrcpy",
        "cloudflared": "Cloudflare.cloudflared",
    }
    for program, package in packages.items():
        if shutil.which(program):
            yield f"{program} is already installed\n"
        else:
            yield f"Installing {program}...\n"
            yield from stream("winget", "install", "--id", package, "-e", "--accept-source-agreements", "--accept-package-agreements")



def find_port(address, kind):
    for attempt in range(5):
        output, error, code = run("adb", "mdns", "services")
        for line in output.splitlines():
            if f"_adb-tls-{kind}._tcp" in line and f"{address}:" in line:
                return line.split()[-1].rsplit(":", 1)[1]
        time.sleep(1)
    return None


def adb_establish(address, code):
    pairing_port = find_port(address, "pairing")
    if pairing_port is None:
        return "", "Pairing port not found, keep the pairing popup open or use manual pair", 1

    output, error, return_code = adb_pair(address, pairing_port, code)
    if return_code != 0 or "Successfully paired" not in output:
        return output, error, 1

    connect_port = find_port(address, "connect")
    if connect_port is None:
        return output, "Paired, but connect port not found, use manual connect", 1

    return adb_connect(address, connect_port)


def adb_pair(address, port, code):
    return run("adb", "pair", f"{address}:{port}", code)


def adb_connect(address, port):
    return run("adb", "connect", f"{address}:{port}")


def adb_disconnect(address, port):
    return run("adb", "disconnect", f"{address}:{port}")


def adb_devices():
    return run("adb", "devices")


def adb_wifi():
    output, error, code = run("adb", "-d", "shell", "ip", "-f", "inet", "addr", "show", "wlan0")
    match = re.search(r"inet (\d+\.\d+\.\d+\.\d+)", output)
    if code != 0 or match is None:
        return output, error or "No Wi-Fi address found", 1

    output, error, code = run("adb", "-d", "tcpip", "5555")
    if code != 0:
        return output, error, code

    time.sleep(2)
    return adb_connect(match.group(1), 5555)


def adb_mirror(address, port):
    return run("scrcpy", f"--tcpip={address}:{port}")


def adb_logs(package_name):
    output, error, code = run("adb", "shell", "pidof", "-s", package_name)
    if not output.strip():
        yield error or f"{package_name} is not running\n"
        return
    yield from stream("adb", "logcat", f"--pid={output.strip()}")


def adb_screenshot(folder):
    result = subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True)
    if result.returncode != 0:
        return "", result.stderr.decode(errors="replace"), result.returncode

    target = Path(folder) / f"screenshot_{int(time.time())}.png"
    target.write_bytes(result.stdout)
    return f"Saved {target}", "", 0


def adb_record(folder, seconds):
    output, error, code = run("adb", "shell", "screenrecord", "--time-limit", str(seconds), "/sdcard/recording.mp4")
    if code != 0:
        return output, error, code

    return run("adb", "pull", "/sdcard/recording.mp4", f"recording_{int(time.time())}.mp4", folder=folder)


def apk_wipe(package_name):
    return run("adb", "shell", "pm", "clear", package_name)


def find_newest_apk(folder):
    packages = list(Path(folder).rglob("*.apk"))
    return max(packages, key=lambda path: path.stat().st_mtime, default=None)


def apk_install(apk_path):
    return run("adb", "install", "-r", str(apk_path))


def kill_port(port):
    output, error, code = run("netstat", "-ano")
    if code != 0:
        return output, error, code

    for line in output.splitlines():
        parts = line.split()
        if len(parts) == 5 and parts[1].endswith(f":{port}") and parts[3] == "LISTENING":
            return run("taskkill", "/PID", parts[4], "/F")

    return "", f"There is nothing there {port}", 1


def local_address():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as connection:
        connection.connect(("8.8.8.8", 80))
        return connection.getsockname()[0]


def copy_address():
    address = local_address()
    result = subprocess.run("clip", input=address, text=True)
    return f"Copied {address}", "", result.returncode


def cf_tunnel(port):
    yield from stream("cloudflared", "tunnel", "--url", f"http://localhost:{port}")


def http_server(folder, port):
    yield f"http://{local_address()}:{port}\n"
    yield from stream(sys.executable, "-u", "-m", "http.server", str(port), folder=folder)


def new_hackatime_project(folder, project_name):
    pretty_name = project_name.strip()
    folder_name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", pretty_name)
    folder_name = re.sub(r"\s+", "_", folder_name).lower().strip("._")
    if not folder_name:
        return "", "That name has no usable characters", 1

    hackatime_project = Path(folder) / folder_name
    try:
        hackatime_project.mkdir()
        (hackatime_project / ".wakatime-project").write_text(pretty_name + "\n", encoding="utf-8")
    except OSError as e:
        return "", str(e), 1

    return f"Created {hackatime_project}", "", 0

def find_junk(folder):
    targets = []
    for root, folders, files in os.walk(folder):
        for name in list(folders):
            if name in ("__pycache__", "build", "dist"):
                targets.append(Path(root) / name)
            if name in ("__pycache__", "build", "dist", ".venv", "node_modules", ".git"):
                folders.remove(name)
    return targets


def delete_junk(targets):
    for target in targets:
        shutil.rmtree(target)
    return f"Deleted {len(targets)} folders", "", 0

def install_package(package_name, confirm):
    if not re.fullmatch(r"[A-Za-z0-9@][A-Za-z0-9._@/+-]*", package_name):
        return "", "That is not a valid package name", 1

    winget = shutil.which("winget")
    npm = shutil.which("npm")
    options = []
    if winget:
        for flag in ("--id", "--moniker", "--name"):
            arguments = [flag, package_name, "-e", "--source", "winget", "--accept-source-agreements"]
            options.append(("winget", [winget, "show", *arguments], [winget, "install", *arguments, "--accept-package-agreements"]))
    options.append(("pip", ["python", "-m", "pip", "index", "versions", package_name], ["python", "-m", "pip", "install", package_name]))
    if npm:
        options.append(("npm", [npm, "view", package_name, "name"], [npm, "install", "-g", package_name]))

    for manager, check, install in options:
        if run(*check)[2] == 0 and confirm(manager, package_name):
            return run(*install)

    return "", "Nothing installed", 1