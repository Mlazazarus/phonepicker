# Random Phone Picker (CSV Dialer Helper)

A lightweight Flask web app that serves a “Next contact” page from a CSV file and gives you a **click-to-call** (`tel:`) link plus **Skip** / **Mark Called** actions. Designed to be run on a computer (server) and accessed from a phone on the same LAN — or securely over **Tailscale** from anywhere.

---

## What this app does

- Loads contacts from a CSV (default: `data/contacts.csv`)
- Picks a “next” number to call (prefers `Called == 0`, otherwise lowest called count)
- Splits cells with multiple phone numbers into separate callable entries
- Provides a simple UI:
  - contact name/title fields
  - phone display
  - clickable “Call” link
  - skip / mark-called buttons

---

## Repo layout

```
random_phone_picker/
  run.py
  requirements.txt
  data/
    contacts.csv
  app/
    __init__.py
    routes.py
    phonebook.py
    templates/
      index.html
    static/
      app.js
      style.css
```

---

## Prerequisites

- Python 3.10+ recommended (3.9 may work; 3.10+ is safest)
- Git (optional, but recommended)
- A phone with a browser
- (Optional) Tailscale on your computer + phone for remote access

---

## Download / Install

### Option A: Clone with Git
```bash
git clone https://github.com/<YOUR_GITHUB_USERNAME>/<YOUR_REPO_NAME>.git
cd <YOUR_REPO_NAME>/random_phone_picker
```

### Option B: Download ZIP from GitHub
1. On GitHub, click **Code → Download ZIP**
2. Unzip it
3. Open a terminal in the folder:
```bash
cd path/to/<repo>/random_phone_picker
```

---

## Python virtual environment setup

### macOS / Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Windows (PowerShell)
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> Tip: If Windows blocks activation scripts, run:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

---

## Configure your CSV

Default CSV path: `data/contacts.csv`

At minimum, you should have these columns:
- `Phone numbers`  (the app reads phone numbers from here)
- `Called`         (the app increments this number)

The app also displays fields like full name / job title / etc. if present in your CSV.

---

## Run the application

From inside `random_phone_picker/` with your venv activated:

```bash
python run.py
```

You should see Flask start up on:
- `http://0.0.0.0:8000`

That means:
- It listens on port **8000**
- It accepts connections from other devices on your network

---

## Access the webpage from your phone (same Wi-Fi)

1. Find your computer’s local IP:
   - macOS:
     ```bash
     ipconfig getifaddr en0
     ```
   - Linux:
     ```bash
     hostname -I
     ```
   - Windows:
     ```powershell
     ipconfig
     ```

2. On your phone (same Wi-Fi), open:
```
http://<COMPUTER_LAN_IP>:8000
```

Example:
```
http://192.168.1.50:8000
```

---

# Remote access with Tailscale (recommended)

This is the easiest way to securely access the page from your phone even when you’re not on the same Wi-Fi.

## 1) Install Tailscale on the server computer
- Download and install Tailscale for your OS:
  - https://tailscale.com/download

Then sign in and connect it to your Tailnet.

## 2) Install Tailscale on your phone
- iPhone: install Tailscale from the App Store
- Android: install Tailscale from Google Play
Sign in with the same account / Tailnet.

## 3) Get the server’s Tailscale IP (or hostname)
On the server computer:
```bash
tailscale ip -4
```

This returns something like:
```
100.x.y.z
```

## 4) On your phone, open the app using the Tailscale IP
In your phone browser:
```
http://100.x.y.z:8000
```

✅ That’s it. You’re accessing the app privately over Tailscale.

---

# Optional: Use a hostname (DNS) instead of an IP

You have a few good options.

## Option 1 (best): Tailscale MagicDNS
MagicDNS lets you reach devices by name inside your Tailnet.

1. Enable **MagicDNS** in your Tailnet admin console.
2. Your server will get a DNS name like:
   - `your-computer-name` (inside the Tailnet)
   - and/or something like `your-computer-name.<tailnet>.ts.net`

Then you can use:
```
http://your-computer-name:8000
```
(or if needed)
```
http://your-computer-name.<tailnet>.ts.net:8000
```

## Option 2: Tailscale Serve (nice URL + optional HTTPS)
If you want a cleaner URL and/or to avoid typing `:8000`, you can use Tailscale’s built-in reverse proxy.

Example (conceptual):
- Proxy port 80 → your local app on 8000

Depending on your Tailscale version, a command like this may work:
```bash
tailscale serve --http=80 http://127.0.0.1:8000
```

Then on your phone you can often open:
```
http://your-computer-name
```

> Note: Tailscale CLI flags can vary by version/OS. If the command differs, check:
> `tailscale serve --help`

---

# Optional: Make it “clickable” to run the server

## Option A: Simple launcher script (recommended, easiest)

### macOS / Linux: `start_server.sh`
Create a file named `start_server.sh` in `random_phone_picker/`:
```bash
#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
source venv/bin/activate
python run.py
```

Make it executable:
```bash
chmod +x start_server.sh
```

Now you can double-click it in many file managers (or run `./start_server.sh`).

### Windows: `start_server.bat`
Create `start_server.bat` in `random_phone_picker/`:
```bat
@echo off
cd /d %~dp0
call venv\Scripts\activate.bat
python run.py
pause
```

Double-click to launch.

---

## Option B: Build a real executable with PyInstaller

### Install PyInstaller
With your venv activated:
```bash
pip install pyinstaller
```

### Build
From `random_phone_picker/`:
```bash
pyinstaller --onefile --name random_phone_picker_server run.py
```

Your executable will appear in:
- `dist/random_phone_picker_server` (macOS/Linux)
- `dist/random_phone_picker_server.exe` (Windows)

Run that executable to start the server.

> Note: If you rely on relative paths like `data/contacts.csv`, you may prefer **Option A** (launcher script),
> or you may need to adjust paths for PyInstaller packaging.

---

# Optional: Add the webpage to your phone home screen

This gives you an “app-like” icon that opens the page instantly.

## iPhone (Safari)
1. Open the site in Safari (e.g. `http://100.x.y.z:8000`)
2. Tap the **Share** icon
3. Tap **Add to Home Screen**
4. Name it and tap **Add**

## Android (Chrome)
1. Open the site in Chrome
2. Tap the **⋮ menu**
3. Tap **Add to Home screen** (or **Install app** if shown)
4. Confirm

---

## Security notes

- Your CSV may contain personal data. Avoid exposing this app publicly on the open internet.
- Using **Tailscale** is the recommended way to access it remotely without opening router ports.
- If you run on a shared machine/network, consider restricting access or placing the CSV somewhere protected.

---

## Troubleshooting

**Phone can’t connect on Wi-Fi**
- Ensure the server is running and listening on `0.0.0.0:8000`
- Ensure phone and server are on the same Wi-Fi network
- Check firewall rules (allow inbound TCP 8000)

**Tailscale connection issues**
- Confirm both devices are signed into the same Tailnet
- Confirm `tailscale status` shows both online
- Try the Tailscale IP directly: `http://100.x.y.z:8000`

---

## License
This project is licensed under the MIT License - see the LICENSE file for details.

