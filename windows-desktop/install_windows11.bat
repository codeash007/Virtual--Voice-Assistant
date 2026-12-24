@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "LOG=%~dp0jarvis_error.log"

where py >nul 2>&1
if errorlevel 1 (
  echo Python 3.10+ is required. Install it from https://www.python.org/downloads/windows/
  echo During setup, enable: Add Python to PATH
  pause
  exit /b 1
)

if not exist .venv\Scripts\python.exe (
  echo Creating local Python environment...
  py -m venv .venv
  if errorlevel 1 goto :fail
)

call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 goto :fail
python -m pip install -r requirements-win11.txt
if errorlevel 1 goto :fail
if not exist data.txt type nul > data.txt

echo.
echo Installation complete. Starting J.A.R.V.I.S...
echo If the app closes, the startup details will be shown below and saved to jarvis_error.log.
python -u jarvis_desktop.py > "%LOG%" 2>&1
if errorlevel 1 goto :fail

echo.
echo J.A.R.V.I.S. closed normally.
pause
exit /b 0

:fail
echo.
echo ================================================
echo J.A.R.V.I.S. could not start. Error details:
echo ================================================
type "%LOG%" 2^>nul
echo.
echo Full log: %LOG%
pause
exit /b 1
