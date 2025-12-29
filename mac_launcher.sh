#!/usr/bin/env bash
set -euo pipefail

# Launch Random Phone Picker Flask server
# - Assumes this script lives in the random_phone_picker/ folder next to run.py
# - Creates a venv if missing
# - Installs requirements if needed
# - Starts the server

cd "$(dirname "$0")"

# Pick a python interpreter
if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  echo "ERROR: Python not found. Install Python 3 first."
  exit 1
fi

# Create venv if missing
if [ ! -d "venv" ]; then
  echo "[*] Creating virtual environment (venv)..."
  "$PY" -m venv venv
fi

# Activate venv
# shellcheck disable=SC1091
source "venv/bin/activate"

# Ensure pip is available/up to date
python -m pip install --upgrade pip >/dev/null

# Install dependencies
if [ -f "requirements.txt" ]; then
  echo "[*] Installing requirements..."
  pip install -r requirements.txt
else
  echo "ERROR: requirements.txt not found. Are you in the random_phone_picker folder?"
  exit 1
fi

# Run server
echo "[*] Starting server..."
echo "    Open: http://127.0.0.1:8000"
echo "    LAN:  http://<your-computer-ip>:8000"
python run.py
