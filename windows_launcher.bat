@echo off
setlocal enabledelayedexpansion

REM Launch Random Phone Picker Flask server
REM - Assumes this script lives in the random_phone_picker\ folder next to run.py
REM - Creates a venv if missing
REM - Installs requirements if needed
REM - Starts the server

cd /d "%~dp0"

REM Pick a python interpreter
set PYTHON=
where py >nul 2>nul && set PYTHON=py
if "%PYTHON%"=="" (
  where python >nul 2>nul && set PYTHON=python
)

if "%PYTHON%"=="" (
  echo ERROR: Python not found. Install Python 3 first.
  pause
  exit /b 1
)

REM Create venv if missing
if not exist "venv\" (
  echo [*] Creating virtual environment (venv^)...
  %PYTHON% -m venv venv
)

REM Activate venv
call "venv\Scripts\activate.bat"
if errorlevel 1 (
  echo ERROR: Failed to activate venv.
  pause
  exit /b 1
)

REM Upgrade pip (quiet-ish)
python -m pip install --upgrade pip >nul 2>nul

REM Install dependencies
if exist "requirements.txt" (
  echo [*] Installing requirements...
  pip install -r requirements.txt
) else (
  echo ERROR: requirements.txt not found. Are you in the random_phone_picker folder?
  pause
  exit /b 1
)

REM Run server
echo [*] Starting server...
echo     Open: http://127.0.0.1:8000
echo     LAN:  http://^<your-computer-ip^>:8000
python run.py

REM Keep window open if the server exits
echo.
echo Server stopped.
pause
endlocal
