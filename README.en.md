# 🖥️ FlyScreen

🌐 **Language:** [Português (Brasil)](README.md) | **English**

**Turn any old or secondary laptop into a dedicated wireless monitor** — booting directly from a USB flash drive (Linux Live USB in Kiosk Mode) or running as a lightweight desktop app on Windows.

Created by **[@daniell.uaii](https://github.com)** powered by [Deskreen](https://deskreen.com).

---

## ✨ Features

- **Kiosk Mode (Live USB):** Minimalist Linux system based on Debian + Openbox + Chromium that boots straight into the receiver interface without loading a heavy desktop environment.
- **Windows Desktop App (`FlyScreen.exe`):** Portable executable that runs on any Windows PC/laptop without requiring a Python installation.
- **Built-in Wi-Fi Manager:** Connect to wireless networks directly from the graphical interface (native support for `nmcli` on Linux and `netsh` on Windows).
- **Quick Connect:** Automatic `:3131` port completion and last-connected IP memory (`localStorage`).
- **Screen Rotation & Fullscreen:** Native screen orientation toggle (`Landscape / Portrait`) on Linux via `xrandr`, `F11` fullscreen shortcut on Windows, and automatic 100% viewport video scaling.

---

## 🚀 How to Use

### 1. On the Primary PC (Host / Transmitter)
1. Install and launch **[Deskreen](https://deskreen.com)**.
2. *(Optional — to extend your desktop instead of only mirroring)*: Install **[Virtual Display Driver](https://github.com)** (open-source) to create a virtual second monitor on Windows and set your display mode to **Extend these displays**.
3. Note the IP address displayed in Deskreen (e.g., `192.168.0.15`).

### 2. On the Receiver Laptop (Choose one option)

#### Option A: Bootable USB Flash Drive (`FlyScreen-OS-Live.iso`)
1. Download the **`FlyScreen-OS-Live.iso`** image from the **[Releases](../../releases)** tab.
2. Flash it onto a USB drive using **[Rufus](https://rufus.ie)** or **[Ventoy](https://ventoy.net)**.
3. Boot the laptop from the USB drive — it will launch directly into the **FlyScreen** receiver screen.
4. Click **Configurar Wi-Fi** (Configure Wi-Fi) in the top-right corner, connect to the same network as your primary PC, enter the host IP, and click **Conectar Monitor** (Connect Monitor).

#### Option B: Windows Application (`FlyScreen.exe`)
1. Download **`FlyScreen.exe`** from the **[Releases](../../releases)** tab.
2. Run the executable, enter the primary PC's IP address, and press **`F11`** to toggle fullscreen mode.

---

## 🛠️ Project Structure

- `index.html`, `style.css`, `app.js` — Receiver web UI and client-side logic.
- `server.py` — Lightweight local HTTP server in pure Python (handles Wi-Fi scanning/connection and screen rotation).
- `app_desktop.py` — Desktop wrapper using `pywebview` with `F11` fullscreen support and CSS injection for Windows.
- `icone.png` / `icone.ico` — Application visual identity and icons.

---

## 📄 License

This project is open-source. Feel free to test, fork, and contribute!
