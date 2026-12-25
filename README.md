<img width="200%" height=auto alt="bannerdevtools" src="https://github.com/user-attachments/assets/c9848300-c23b-48d2-8a45-03bf104e9b77" />

<div align="center">
  
[![PyPI](https://img.shields.io/pypi/v/devtools-tui)](https://pypi.org/project/devtools-tui/)
[![Python](https://img.shields.io/pypi/pyversions/devtools-tui)](https://pypi.org/project/devtools-tui/)
[![Downloads](https://img.shields.io/pypi/dm/devtools-tui)](https://pypistats.org/packages/devtools-tui)
[![Platform](https://img.shields.io/badge/platform-Windows-0078D4)](https://pypi.org/project/devtools-tui/)
[![Stars](https://img.shields.io/github/stars/THEbluefirestudios/devtools-tui)](https://github.com/THEbluefirestudios/devtools-tui/stargazers)
[![License](https://img.shields.io/github/license/THEbluefirestudios/devtools-tui)](https://github.com/THEbluefirestudios/devtools-tui/blob/main/LICENSE)

</div>

---

Devtools is an intuitive set of tools for the average developer, bundled in a neat CLI you can install with one command.

## How do I Install?

```
pipx install devtools-tui
```
Is the simplest and most recommended method, then to use you can run:
```
devtools
```
`devtools-cli` works too.

No pipx yet? Use normal `pip` or get `pipx`

```
python -m pip install --user pipx
python -m pipx ensurepath
```

Restart your terminal after that.

## Requirements

- Windows
- Python 3.9 or newer
- `adb`, `scrcpy` and `cloudflared` for the tools that use them

You can install those last three from inside the app with `Project > Install Dependencies` (uses winget). Restart the terminal afterwards.

## Controls

Exactly what you expect from a TUI, use up/down arrow keys to move selection, enter key to enter value/open a menu/start tool action, and Esc to go back to previous menu/exit devtools.
Select **Current Working Directory** on the main menu to pick the folder you want to work in.

## Tools

### Connect

- **Establish ADB Connection**: Pairs and connects in one go using just the IP and pairing code using ADB
- **ADB Pair**: Manual ADB wireless pairing, the usual one
- **ADB Wireless via USB**: Plug in your device, the program finds it, establishes an ADB connection, and then you can disconnect
- **ADB Connect**: Manual ADB wireless connecting,, the usual one
- **Disconnect ADB**: Disconnect a device connected by ADB
- **View Connected Devices**: List what ADB can connect to

### Phone

- **Mirror Screen**: Show your phone on your PC with `scrcpy`
- **Install APK**: Install an APK, newest one in the folder is pre-filled
- **View App Logs**: Live log for the running app
- **Take Screenshot**: Save a screenshot of the app to your folder
- **Record Screen**: Record up to 180 seconds from your phone
- **Wipe App Data**: Reset an app, it will ask for confirmation dw

### Network

- **Serve Folder**: Host the current folder locally
- **Kill Port**: Stop whatever is listening on a port
- **Copy Local IP**: Copy your PRIVATE (not public), thone that starts with `192.168`) IP to the clipboard.
- **Cloudflare Tunnel**: Tunnel from a public domain to a local port via Cloudflare

### Project

- **Install Dependencies**: Install adb, scrcpy and cloudflared, Devtools thing
- **New Hackatime Project**: Creates a new folder with a `.wakatime-project` file so Hackatime starts tracking
- **Install Package**: Install an exact package name on winget, pip or npm, it checks all 3. It will find the package, then ask for confirmation before installing
- **Find and Delete all Junk**: Remove `__pycache__`, `build` and `dist` junk folders will ask for confirmation first

## License

See [LICENSE](LICENSE) (its MIT).

---
<div align="center">
  
Made with <3 by THEbluefirestudios

</div>
