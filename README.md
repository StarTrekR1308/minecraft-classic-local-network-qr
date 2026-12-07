# Minecraft Classic Offline - Local, Network & QR Edition

Version 1.1.0

A standalone desktop app for playing the browser version of Minecraft Classic offline. It shows a local link, a network link, and a QR code so other devices on the same Wi-Fi or LAN can join.

Download the app from Releases. The release builds are standalone. You do not need Python, Node.js, or any other runtime. Download, extract if needed, and start the app.

The app shows:

- Server status
- A local link for this computer
- A network link for other devices on the same Wi-Fi or LAN
- A QR code for the network link
- Buttons to start this PC only, start for the whole network, stop, open the browser, and copy the network link

## Other editions

- Local-only edition, this PC only: https://github.com/StarTrekR1308/minecraft-classic-website-full-offline-build
- LAN edition, ZIP and terminal server: https://github.com/StarTrekR1308/minecraft-classic-lan
- Local, Network & QR edition, this app: https://github.com/StarTrekR1308/minecraft-classic-local-network-qr
- LAN multiplayer edition, standalone app: https://github.com/StarTrekR1308/minecraft-classic-lan-multiplayer

## Download

Open the [latest release](../../releases/latest) and download the file for your system:

| System | File | How to start |
| --- | --- | --- |
| Windows | `McClassic-Local-Network-QR-Windows.exe` | Double-click it |
| macOS Apple Silicon | `McClassic-Local-Network-QR-macOS-AppleSilicon.zip` | Extract it and open `McClassic-Local-Network-QR.app` |
| macOS Intel | `McClassic-Local-Network-QR-macOS-Intel.zip` | Extract it and open `McClassic-Local-Network-QR.app` |
| Linux | `McClassic-Local-Network-QR-Linux.tar.gz` | Extract it and run `./McClassic-Local-Network-QR` |

On macOS, choose **Apple Silicon** for M1, M2, M3, M4, and newer Macs. Choose **Intel** for older Intel Macs.

### Windows

Windows SmartScreen may show a warning because the app is not signed. Click **More info** and then **Run anyway**.

### macOS

macOS Gatekeeper may block the unsigned app. Right-click `McClassic-Local-Network-QR.app`, choose **Open**, and confirm. If macOS still blocks it, open Terminal in the folder and run:

```bash
xattr -dr com.apple.quarantine McClassic-Local-Network-QR.app
```

Then open the app again.

### Linux

After extracting:

```bash
chmod +x McClassic-Local-Network-QR
./McClassic-Local-Network-QR
```

If Tk is missing on a very old Linux system, install the Tk package for your distribution. The release build includes Python and the app dependencies, but it may still use the system Tk libraries on Linux.

## Use the app

1. Open the app.
2. Click **Start for the whole network** to let other devices connect.
3. The app shows the local link, the network link, and a QR code.
4. On another device, connect to the same Wi-Fi or LAN and open the network link, or scan the QR code.
5. Keep the app open while people are playing.
6. Click **Stop server** when you are done.

Click **Start for this PC only** if you do not want other devices to connect.

If another device cannot connect, allow the app through the firewall when your system asks. On macOS, check **System Settings → Network → Firewall → Options**. On Windows, allow the app on private networks.

Do not forward the port on your router. This is for a trusted local network only.

## Important notes

- This is not online multiplayer. Each device plays its own singleplayer world. The original multiplayer backend is disabled.
- Saves are stored in each browser's local storage for the address and port used to open the game.
- The app does not modify the game files.
- The app needs a browser with WebGL on each device that plays.

## What the app does

The original game checks an online configuration API at startup. If the check fails, the game stays on the loading screen.

The app runs a small local web server that:

1. Serves the game page.
2. Replaces the original online API address with the address the page was opened on.
3. Answers the startup check locally.
4. Serves the textures, sounds, fonts, and level worker.

Because the API address is based on the address in the browser, a phone opening `http://192.168.1.23:8123/` also sends its API request to `http://192.168.1.23:8123/`.

## Build from source

You only need this if you want to build the app yourself. Normal users should download a release.

Requirements:

- Python 3.10 or newer
- Tkinter
- Internet access for the first build so pip can install dependencies

Install the build requirements:

```bash
python3 -m pip install -r requirements-build.txt
```

Build:

```bash
python3 build.py
```

The output is in `dist/`.

On macOS, PyInstaller creates `dist/McClassic-Local-Network-QR.app`. On Windows, it creates `dist/McClassic-Local-Network-QR.exe`. On Linux, it creates `dist/McClassic-Local-Network-QR`.

## Troubleshooting

**The app does not start on macOS.**

Right-click the app and choose **Open**, or remove the quarantine flag with the `xattr` command above.

**The app does not start on Windows.**

Click **More info → Run anyway** in the SmartScreen prompt. If your antivirus blocks it, allow the app or build it yourself from source.

**Another device cannot connect.**

- Make sure both devices are on the same Wi-Fi or LAN.
- Use the network link, not the local link.
- Allow the app through the firewall.
- Guest Wi-Fi networks often block communication between devices.

**The game stays on the loading screen.**

Open the link shown by the app. Do not open the HTML file directly from Finder or Explorer. Browsers block the worker and local API requests on `file://` pages.

**No sound.**

Click or tap inside the game once. Browsers only start audio after a user interaction.

**The game is slow.**

Close other tabs and apps. The game uses WebGL and needs a reasonably modern GPU.

## Credits

The gathered Minecraft Classic files used in this build came from a McClassic.zip shared by AwesomeDragon97:

https://www.mediafire.com/file/n6pkltd2kypv25d/McClassic.zip/file

## License and disclaimer

The app code and documentation are released under the MIT license. See `LICENSE`.

The Minecraft Classic game files are not part of that license. Read `DISCLAIMER.md` before redistributing anything.
