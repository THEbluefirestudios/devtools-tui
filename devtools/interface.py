from colorama import Fore, Back, just_fix_windows_console, Style
import os
from random import randint
from pathlib import Path
import msvcrt
from tkinter import Tk, filedialog
import inspect
from functools import partial
import threading
import time
from collections import deque
from queue import Queue

try:
    from devtools import tools
except ImportError:
    import tools
#visual demo

width = os.get_terminal_size().columns

height = os.get_terminal_size().lines


if (randint(0, 100) > 5):# its hard to read on purpose :)
    LOGO = ["     _            _              _                   ","  __| | _____   _| |_ ___   ___ | |___     __________"," / _` |/ _ \\ \\ / / __/ _ \\ / _ \\| / __|   |>_        |","| (_| |  __/\\ V /| || (_) | (_) | \\__ \\   |          |"," \\__,_|\\___| \\_/  \\__\\___/ \\___/|_|___/   |__________|"] if width >=54 else ["devtools [>_  ]"] 
else:
    LOGO = ["     _            _              _                   ","  __| | _____   _| |_ ___   ___ | |___     __________"," / _` |/ _ \\ \\ / / __/ _ \\ / _ \\| / __|   |          |","| (_| |  __/\\ V /| || (_) | (_) | \\__ \\   |   >__<   |"," \\__,_|\\___| \\_/  \\__\\___/ \\___/|_|___/   |__________|"] if width >=54 else ["devtools [>_< ]"]

MAIN_OPTIONS = [
    "Connect",
    "Phone",
    "Network",
    "Project"
]

CONNECT_OPTIONS = [
    "Establish ADB Connection",
    "ADB Pair",
    "ADB Wireless via USB",# trust me it makes sense
    "ADB Connect",
    "Disconnect ADB",
    "View Connected Devices"
]

PHONE_OPTIONS = [
    "Mirror Screen",
    "Install APK",
    "View App Logs",
    "Take Screenshot",
    "Record Screen",
    "Wipe App Data"
]

NETWORK_OPTIONS = [
    "Serve Folder",
    "Kill Port",
    "Copy Local IP",
    "Cloudflare Tunnel"
]

PROJECT_OPTIONS = [
    "Install Dependencies",
    "New Hackatime Project",
    "Install Package",
    "Find and Delete all Junk"
]

SUB_MENUS = [CONNECT_OPTIONS, PHONE_OPTIONS, NETWORK_OPTIONS, PROJECT_OPTIONS]

GO_BACK = "Go Back"
QUIT = "Quit and Exit"

ART = {
    "Connect": r"""
┌─┐           ┌────┐
│ │  · ) ) )  └─┬┬─┘
└─┘            ‾‾‾‾                   
""",
    "Phone": r"""
┌▬┐
│ │
└○┘
""",
    "Network": r"""
╭─────╮
 ╭───╮
   •
""",
    "Project": r"""
┌─┐▁▁▁▁
│      │
└──────┘
"""
}

current_directory =  str(Path.home())

current_option = 0

def say(text="", color=Fore.WHITE):
    print(color + Back.BLACK + text[:width].ljust(width) + Style.RESET_ALL)

def wrap_lines(text):
    room = max(1, width - 4)
    rows = []
    for line in text.splitlines():
        line = line.expandtabs()
        rows += ["  " + line[start:start + room] for start in range(0, max(1, len(line)), room)]
    return rows

def say_output(text, color=Fore.WHITE):
    for row in wrap_lines(text):
        say(row, color)
# i was a very good drawer wheen i was 5 years old

def draw_block(lines, color):
    block = max(len(line) for line in lines)
    for line in lines:
        say(line.ljust(block).center(width), color)

def draw_header(heading=""):
    clear()
    draw_block(LOGO, Fore.BLUE)
    say("─" * width, Fore.LIGHTBLUE_EX)
    if heading:
        say(f"  {heading}", Fore.CYAN)

def draw_art(category):
    if category in ART:
        say()
        draw_block(ART[category].strip("\n").splitlines(), Fore.LIGHTBLUE_EX)

def draw_tool_header(category, name):
    draw_header(f"{category}  >  {name}")
    say(f"  Folder: {current_directory}", Fore.LIGHTBLACK_EX)
    say()

def draw_row(text, selected):
    label = f"► {text} ◄" if selected else f"▻ {text}"
    if text == QUIT:
        color = Fore.WHITE + Back.RED if selected else Fore.RED + Back.BLACK
    elif "Current Working" in text:
        color = (Fore.BLUE if selected else Fore.CYAN) + Back.BLACK
    else:
        color = (Fore.YELLOW if selected else Fore.LIGHTBLUE_EX) + Back.BLACK
    print(color + label[:width].ljust(width) + Style.RESET_ALL)

def move_selection(direction, list_name, cwd, category):
    global current_option
    current_option = (current_option + direction) % (len(list_name) + cwd)
    draw_header(category)

    if cwd:
        draw_row(f"Current Working Directory: {current_directory}", current_option == len(list_name))
    say()
    for index, option in enumerate(list_name):
        if option in (GO_BACK, QUIT):
            say()
        draw_row(option, index == current_option)

    draw_art(category)

def flush_keys():#writing 2line funcs coz mscvrt methods are unreadable
    while msvcrt.kbhit():
        msvcrt.getwch()

def pick_folder():# it uses gui ohnooooooooooooooo
    global current_directory
    root = Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    chosen = filedialog.askdirectory(parent=root, initialdir=current_directory)
    root.destroy()
    if chosen:
        current_directory = str(Path(chosen))
    flush_keys()

def choose(options, cwd, start=0, category=""): #red pill or blue pill
    global current_option
    current_option = start
    move_selection(0, options, cwd, category)
    while True:
        key = msvcrt.getwch()
        if key in ("\x00", "\xe0"):
            arrow = msvcrt.getwch()
            if arrow == "H":
                move_selection(-1, options, cwd, category)
            elif arrow == "P":
                move_selection(1, options, cwd, category)
        elif key == "\x1b":
            return None
        elif key == "\r":
            if cwd and current_option == len(options):
                pick_folder()
                move_selection(0, options, cwd, category)
            else:
                return current_option

def confirm(question): # yes or no
    flush_keys()
    prompt = f"  {question} (y/n) "
    say()
    print(Fore.YELLOW + Back.BLACK + prompt, end="", flush=True)
    answer = msvcrt.getwch().lower() == "y"
    print(("y" if answer else "n").ljust(width - len(prompt)) + Style.RESET_ALL)
    flush_keys()
    return answer

def confirm_package(manager, identifier):
    return confirm(f"Install {identifier} using {manager}?")

def form(category, name, fields):
    values = [default for label, default in fields]
    active = 0
    box = max(10, min(50, width - 6))
    while True:
        draw_tool_header(category, name)
        for index, (label, default) in enumerate(fields):
            color = Fore.YELLOW if index == active else Fore.LIGHTBLUE_EX
            text = values[index] + ("_" if index == active else "")
            say(f"  {label}", color)
            say("  ┌" + "─" * box + "┐", color)# an hr of googling to find these chars and the ones in the ascii art, looks gud tho
            say("  │ " + text[-(box - 2):].ljust(box - 2) + " │", color)
            say("  └" + "─" * box + "┘", color)
        say()
        draw_row(GO_BACK, active == len(fields))
        say()
        say("  enter: next / run    up/down: move    esc: back", Fore.LIGHTBLACK_EX)
        draw_art(category)

        key = msvcrt.getwch()
        if key in ("\x00", "\xe0"):
            arrow = msvcrt.getwch()
            if arrow == "H":
                active = (active - 1) % (len(fields) + 1)
            elif arrow == "P":
                active = (active + 1) % (len(fields) + 1)
        elif key == "\x1b":
            return None
        elif key == "\r":
            if active == len(fields):
                return None
            cleaned = [value.strip().strip('"') for value in values]
            if active < len(fields) - 1:
                active += 1
            elif all(cleaned):
                return cleaned
            else:
                active = cleaned.index("")
        elif key == "\b" and active < len(fields):
            values[active] = values[active][:-1]
        elif key.isprintable() and active < len(fields):
            values[active] += key

def is_broad_folder():
    folder = Path(current_directory).resolve()
    home = Path.home().resolve()
    return folder == home or folder in home.parents

def wipe_app(package_name):
    if not confirm(f"Delete ALL data of {package_name}?"):
        return "", "Cancelled", 1
    return tools.apk_wipe(package_name)

def serve_folder(port):
    if is_broad_folder() and not confirm("This shares your whole user folder or drive on your network. Sure?"):
        return "", "Cancelled", 1
    return tools.http_server(current_directory, port)

def nuke_junk():
    if is_broad_folder():
        return "", "Pick a project folder first, nuking your whole user folder or drive is a bad time", 1
    targets = tools.find_junk(current_directory)
    if not targets:
        return "Already clean", "", 0
    say_output("\n".join(str(target) for target in targets))
    if not confirm(f"Delete these {len(targets)} folders?"):
        return "", "Cancelled", 1
    return tools.delete_junk(targets)

def default_apk():
    if is_broad_folder():
        return ""
    newest = tools.find_newest_apk(current_directory)
    return str(newest) if newest else ""

def get_tool(name): #ihhh u cant read it? me neither
    ip, package, folder = "Phone IP", "Package name", current_directory
    action, *fields = {
        "Establish ADB Connection": (tools.adb_establish, ip, "Pairing code"),
        "ADB Pair": (tools.adb_pair, ip, "Pairing port", "Pairing code"),
        "ADB Wireless via USB": (tools.adb_wifi,),
        "ADB Connect": (tools.adb_connect, ip, "Port=5555"),
        "Disconnect ADB": (tools.adb_disconnect, ip, "Port=5555"),
        "View Connected Devices": (tools.adb_devices,),
        "Mirror Screen": (tools.adb_mirror, ip, "Port=5555"),
        "Install APK": (tools.apk_install,),
        "View App Logs": (tools.adb_logs, package),
        "Take Screenshot": (partial(tools.adb_screenshot, folder),),
        "Record Screen": (partial(tools.adb_record, folder), "Seconds (max 180)=15"),
        "Wipe App Data": (wipe_app, package),
        "Serve Folder": (serve_folder, "Port=8000"),
        "Kill Port": (tools.kill_port, "Port"),
        "Copy Local IP": (tools.copy_address,),
        "Cloudflare Tunnel": (tools.cf_tunnel, "Port=8000"),
        "Install Dependencies": (tools.install_dependencies,),
        "New Hackatime Project": (partial(tools.new_hackatime_project, folder), "Project name"),
        "Install Package": (partial(tools.install_package, confirm=confirm_package), package),
        "Find and Delete all Junk": (nuke_junk,),
    }[name]
    if name == "Install APK":
        fields = [f"APK path={default_apk()}"]
    return [field.partition("=")[::2] for field in fields], action

def show_result(result):
    output, error, code = result
    failed = code != 0 or output.lower().startswith("failed")
    if output.strip():
        say_output(output.rstrip())
    if error.strip():
        say_output(error.rstrip(), Fore.RED if failed else Fore.YELLOW)
    say()
    say("  Failed" if failed else "  Done", Fore.RED if failed else Fore.GREEN)

def wait_back(category):
    say()
    draw_row(GO_BACK, True)
    draw_art(category)
    flush_keys()
    while msvcrt.getwch() not in ("\r", "\x1b"):
        pass

def run_stream(category, name, result): # this is for line neverending unless ctrl+c funcs
    lines = Queue()
    stop = threading.Event()

    def read():
        try:
            for line in result:
                if stop.is_set():
                    break
                lines.put(line)
        except Exception as error:
            lines.put(error)
        finally:
            result.close()
            lines.put(None)

    worker = threading.Thread(target=read, daemon=True)
    worker.start()
    buttons = [GO_BACK, QUIT]
    rows = deque(maxlen=500)
    art_height = len(ART[category].strip("\n").splitlines())
    pinned = ""
    status = "Running..."
    selected = 0
    changed = True
    drawn = 0
    flush_keys()
    try:
        while True:
            for count in range(500):
                if lines.empty():
                    break
                line = lines.get()
                changed = True
                if line is None:
                    status = "Finished"
                elif isinstance(line, Exception):
                    raise line
                else:
                    if line.startswith("http://") or ".trycloudflare.com" in line:
                        pinned = line.strip()
                    rows.extend(wrap_lines(line))

            if changed and time.monotonic() - drawn >= 0.1:
                draw_tool_header(category, name)
                if pinned:
                    say(f"  {pinned}", Fore.CYAN)
                    say()
                room = max(3, os.get_terminal_size().lines - len(LOGO) - art_height - 13)
                for row in list(rows)[-room:]:
                    say(row)
                say(f"  {status}", Fore.GREEN)
                say()
                draw_row(GO_BACK, selected == 0)
                say()
                draw_row(QUIT, selected == 1)
                draw_art(category)
                changed = False
                drawn = time.monotonic()

            if not msvcrt.kbhit():
                time.sleep(0.05)
                continue

            key = msvcrt.getwch()
            if key in ("\x00", "\xe0"):
                if msvcrt.getwch() in ("H", "P"):
                    selected = (selected + 1) % len(buttons)
                    changed = True
                    drawn = 0
            elif key == "\x1b":
                return
            elif key == "\r":
                if buttons[selected] == GO_BACK:
                    return
                if confirm("Quit devtools?"):
                    clear()
                    raise SystemExit
                changed = True
    finally:
        stop.set()
        tools.stop_streams()#type: ignore
        worker.join(timeout=2)

def run_tool(category, name):
    try:
        fields, action = get_tool(name)
        values = form(category, name, fields) if fields else []
        if values is None:
            return
        draw_tool_header(category, name)
        say("  Working...", Fore.LIGHTBLACK_EX)
        result = action(*values)
        if inspect.isgenerator(result):
            run_stream(category, name, result)
            return
        show_result(result)
    except KeyboardInterrupt:
        say("  Stopped", Fore.YELLOW)
    except FileNotFoundError as error:
        say(f"  Missing program or file: {error.filename or error}", Fore.RED)
        say("  Try Project > Install Dependencies", Fore.YELLOW)
    except Exception as error:
        say(f"  Failed: {error}", Fore.RED)
    wait_back(category)

def open_category(index):
    category = MAIN_OPTIONS[index]
    options = SUB_MENUS[index] + [GO_BACK]
    selected = 0
    while True:
        selected = choose(options, False, selected, category)
        if selected is None or options[selected] == GO_BACK:
            return
        run_tool(category, options[selected])

def clear():
    print("\033[H\033[J\033[3J", end="", flush=True) # me learn from mistakes, its ansi now, not "cls"

def main():
    just_fix_windows_console()# love the directness colorama
    options = MAIN_OPTIONS + [QUIT]
    main_choice = 0
    while True:
        choice = choose(options, True, main_choice)
        if choice is None or options[choice] == QUIT:
            draw_header()
            if confirm("Quit devtools?"):
                break
        else:
            main_choice = choice
            open_category(choice)
    clear()

if __name__ == "__main__":
    main()