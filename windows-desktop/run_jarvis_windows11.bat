@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "LOG=%~dp0jarvis_error.log"

if not exist .venv\Scripts\python.exe (
  echo Please run install_windows11.bat first.
  pause
  exit /b 1
)

.venv\Scripts\python.exe -u jarvis_desktop.py > "%LOG%" 2>&1
if errorlevel 1 (
  echo.
  echo J.A.R.V.I.S. failed to start. Error details:
  type "%LOG%"
  echo.
  echo Full log: %LOG%
) else (
  echo J.A.R.V.I.S. closed normally.
)
pause
