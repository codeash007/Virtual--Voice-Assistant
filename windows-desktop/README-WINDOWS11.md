# J.A.R.V.I.S. — Windows 11 Desktop Edition

This is the rebuilt desktop edition of the original J.A.R.V.I.S. assistant. It uses a Tkinter command console, background microphone listening, Windows text-to-speech, browser-safe web actions, local memory, optional screenshots, CPU reporting, and OpenCV face authentication.

## Install

Install Python 3.10 or newer on Windows 11 from python.org and enable **Add Python to PATH**. Keep this folder somewhere writable, then double-click `install_windows11.bat`. The script creates a local `.venv`, installs the Windows dependencies, and launches the application.

For manual setup, open PowerShell in this folder and run `py -m venv .venv`, `.venv\Scripts\Activate.ps1`, `python -m pip install -r requirements-win11.txt`, then `python jarvis_desktop.py`.

## Voice commands

Click **START VOICE LISTENER**, allow microphone access in Windows, and speak commands such as “what time is it”, “open YouTube”, “search renewable energy”, “tell me a joke”, “weather”, “define resilient”, “take a screenshot”, “remember that my demo is ready”, and “open calculator”. The app keeps microphone work in a background listener so the GUI stays responsive.

Speech recognition uses Google's online recognizer through the SpeechRecognition package. If the internet is unavailable, text commands and speech output still remain available. For fully offline speech recognition, a future build can add a local Whisper/Vosk model.

## Face recognition

Click **AUTHENTICATE FACE**. The app expects `Face-Recognition/trainer/trainer.yml` and the included Haar cascade. If the existing trainer was created for another person, regenerate the dataset and trainer using the scripts in `Face-Recognition`, then update the label name in your own copy. Windows Camera permission must be enabled under Settings → Privacy & security → Camera.

## Safety

Websites and applications are opened only from explicit recognized commands. Shutdown and restart ask for a confirmation dialog. Email sending, arbitrary shell commands, file deletion, and hidden background automation are not enabled by default. This keeps the assistant useful without allowing a mistaken voice phrase to damage the PC.

## Important files

`jarvis_desktop.py` is the new main entrypoint. `requirements-win11.txt` is the clean dependency list. `install_windows11.bat` is the installer/launcher. The old `jarvis.py` and helper modules are preserved as the original legacy implementation for reference.
