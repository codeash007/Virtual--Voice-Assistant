# J.A.R.V.I.S. — Virtual Voice Assistant

![J.A.R.V.I.S. project preview](docs/jarvis-preview.png)

J.A.R.V.I.S. is a voice assistant project by [Ashish Kumar Dubey](https://github.com/codeash007). This repository now contains both the original browser voice-assistant archive and a rebuilt Windows 11 desktop edition with microphone input, spoken responses, optional face authentication, local memory, useful web lookups, and safe PC automation.

## Windows 11 desktop edition

The recommended build is available in [`windows-desktop/`](windows-desktop/). It is designed for Windows 11 and includes a Tkinter command console, background microphone recording, Google speech recognition through `SpeechRecognition`, Windows text-to-speech through `pyttsx3`, OpenCV face authentication, browser actions, screenshots, CPU reporting, local memory, and Notepad/Calculator shortcuts.

The desktop build intentionally asks for confirmation before shutdown or restart. Arbitrary shell commands, hidden file deletion, email credentials, and silent destructive automation are not enabled by default.

### Installation

Download or clone this repository on Windows 11, open the `windows-desktop` folder, and double-click [`install_windows11.bat`](windows-desktop/install_windows11.bat). It creates a local Python environment and installs the Python 3.14-compatible dependencies. The microphone implementation uses `sounddevice` and NumPy, so the old PyAudio C++ build problem is avoided.

For a manual installation:

```powershell
cd windows-desktop
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-win11.txt
python jarvis_desktop.py
```

Allow microphone and camera access when Windows asks. The detailed guide is in [`README-WINDOWS11.md`](windows-desktop/README-WINDOWS11.md).

### Example voice commands

Try “what time is it”, “open YouTube”, “search renewable energy”, “tell me a joke”, “weather”, “define resilient”, “take a screenshot”, “remember that my demo is ready”, “open calculator”, or “authenticate my face”. Voice recognition uses an internet connection for Google’s speech endpoint; text commands and local speech output remain available if online lookup services are unavailable.

The included face trainer may need to be retrained for the current Windows user. The Haar cascade is included, and the face-authentication button reports clear errors when the webcam, model, or OpenCV face module is missing.

## Original browser project

The original JavaScript voice-assistant source remains available in [`Virtual- Voice Assistant.zip`](Virtual-%20Voice%20Assistant.zip). Extract it and open the nested `index.html` in a modern browser, or serve it over HTTP. Browser microphone permission and Web Speech API support are required.

## Project structure

| Path | Purpose |
| --- | --- |
| `windows-desktop/jarvis_desktop.py` | Windows 11 desktop application entrypoint |
| `windows-desktop/install_windows11.bat` | One-click environment setup and launcher |
| `windows-desktop/requirements-win11.txt` | Python 3.14-compatible dependencies |
| `windows-desktop/Face-Recognition/` | Haar cascade and face trainer assets |
| `Virtual- Voice Assistant.zip` | Original browser voice-assistant archive |
| `docs/jarvis-preview.png` | Project preview screenshot |

## Author

Made by **Ashish Kumar Dubey**. The desktop edition is a safe, practical adaptation of the original J.A.R.V.I.S. concept for Windows 11.
