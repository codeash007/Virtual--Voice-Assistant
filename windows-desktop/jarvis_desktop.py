"""Windows 11 desktop J.A.R.V.I.S. assistant.

Run with: python jarvis_desktop.py
The app keeps microphone work off the Tkinter UI thread and requires explicit
confirmation before any potentially disruptive system action.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import platform
import subprocess
import threading
import time
import webbrowser
from pathlib import Path
from queue import Queue, Empty
from urllib.parse import quote_plus

import tkinter as tk
from tkinter import messagebox, scrolledtext

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None
try:
    import speech_recognition as sr
except ImportError:
    sr = None
try:
    import numpy as np
    import sounddevice as sd
except ImportError:
    np = None
    sd = None
try:
    import requests
except ImportError:
    requests = None

try:
    import cv2
except ImportError:
    cv2 = None

APP_DIR = Path(__file__).resolve().parent
MEMORY_FILE = APP_DIR / "data.txt"
FACE_MODEL = APP_DIR / "Face-Recognition" / "trainer" / "trainer.yml"
FACE_CASCADE = APP_DIR / "Face-Recognition" / "haarcascade_frontalface_default.xml"

BG = "#081117"
PANEL = "#0d1d25"
LINE = "#20414b"
TEXT = "#e8f5f2"
MUTED = "#8aa5aa"
CYAN = "#61f3e5"
AMBER = "#f5bd68"
RED = "#ff766d"


def open_url(url: str) -> str:
    webbrowser.open_new_tab(url)
    return f"Opening {url} in your default browser."


class JarvisCore:
    def __init__(self, emit, confirm):
        self.emit = emit
        self.confirm = confirm
        self.tts_lock = threading.Lock()
        self.engine = None
        self.voices = []
        if pyttsx3:
            try:
                self.engine = pyttsx3.init()
                self.voices = self.engine.getProperty("voices") or []
            except Exception as exc:
                self.emit(f"Speech output unavailable: {exc}", "WARN")
        self.listener = None
        self.voice_thread = None
        self.voice_stop = threading.Event()
        self.recognizer = sr.Recognizer() if sr else None
        self.listening = False

    def speak(self, text: str):
        self.emit(text, "J.A.R.V.I.S.")
        if not self.engine:
            return
        def say():
            with self.tts_lock:
                try:
                    self.engine.say(text)
                    self.engine.runAndWait()
                except Exception as exc:
                    self.emit(f"Voice output error: {exc}", "WARN")
        threading.Thread(target=say, daemon=True).start()

    def start_voice(self):
        if not sr or not self.recognizer or sd is None or np is None:
            self.emit("Voice dependencies are incomplete. Run install_windows11.bat again.", "WARN")
            return
        if self.listening:
            self.emit("Voice listener is already active.", "SYSTEM")
            return
        try:
            sd.query_devices(kind="input")
            self.voice_stop.clear()
            self.voice_thread = threading.Thread(target=self._voice_loop, daemon=True)
            self.voice_thread.start()
            self.listening = True
            self.emit("Voice listener active. Say a command.", "SYSTEM")
        except Exception as exc:
            self.emit(f"Microphone could not start: {exc}", "WARN")

    def stop_voice(self):
        self.voice_stop.set()
        self.listener = None
        self.listening = False
        self.emit("Voice listener stopped.", "SYSTEM")

    def _voice_loop(self):
        sample_rate = 16000
        seconds = 5
        while not self.voice_stop.is_set():
            try:
                recording = sd.rec(int(seconds * sample_rate), samplerate=sample_rate, channels=1, dtype="float32")
                sd.wait()
                if self.voice_stop.is_set():
                    break
                pcm = np.clip(recording * 32767, -32768, 32767).astype(np.int16).tobytes()
                audio = sr.AudioData(pcm, sample_rate, 2)
                self._voice_callback(self.recognizer, audio)
            except Exception as exc:
                self.emit(f"Microphone error: {exc}", "WARN")
                time.sleep(1)

    def _voice_callback(self, recognizer, audio):
        try:
            query = recognizer.recognize_google(audio, language="en-IN")
            self.emit(f"Heard: {query}", "VOICE")
            self.execute(query)
        except Exception as exc:
            if sr and isinstance(exc, sr.UnknownValueError):
                self.emit("I could not understand that. Please repeat.", "VOICE")
            elif sr and isinstance(exc, sr.RequestError):
                self.emit("Online speech recognition is unavailable. Check your internet connection.", "WARN")

    def execute(self, raw: str):
        query = raw.strip()
        if not query:
            return
        self.emit(query, "YOU")
        low = query.lower()
        try:
            if low in {"hello", "hi", "hey", "jarvis"}:
                return self.speak("Hello. I am online and ready.")
            if "what can you do" in low or low == "help":
                return self.speak("I can open safe websites, search the web, read Wikipedia summaries, check weather, define words, tell time, take screenshots, manage memory, and report CPU usage.")
            if "time" in low or "date" in low:
                return self.speak(dt.datetime.now().strftime("It is %A, %d %B %Y, %I:%M %p."))
            if "joke" in low:
                return self.speak("Why did the computer go to the doctor? It had a virus.")
            if low.startswith("open youtube"):
                return self.speak(open_url("https://youtube.com"))
            if low.startswith("open google"):
                return self.speak(open_url("https://google.com"))
            if low.startswith("open amazon"):
                return self.speak(open_url("https://amazon.com"))
            if low.startswith("open stackoverflow"):
                return self.speak(open_url("https://stackoverflow.com"))
            if low.startswith("search youtube"):
                term = query[len("search youtube"):].strip() or "latest technology"
                return self.speak(open_url("https://www.youtube.com/results?search_query=" + quote_plus(term)))
            if low.startswith("search") or low.startswith("google"):
                term = query.split(" ", 1)[1] if " " in query else "J.A.R.V.I.S."
                return self.speak(open_url("https://www.google.com/search?q=" + quote_plus(term)))
            if low.startswith("wikipedia") or low.startswith("who is") or low.startswith("what is"):
                term = query
                for prefix in ("wikipedia", "who is", "what is"):
                    if low.startswith(prefix):
                        term = query[len(prefix):].strip()
                        break
                return self.wikipedia(term)
            if low.startswith("define") or low.startswith("dictionary"):
                word = query.split(" ", 1)[1].strip() if " " in query else ""
                return self.define(word)
            if "weather" in low or "temperature" in low:
                return self.weather()
            if "screenshot" in low:
                return self.screenshot()
            if "cpu" in low or "system usage" in low:
                return self.cpu()
            if low.startswith("remember"):
                note = query.split(" ", 1)[1].strip() if " " in query else ""
                return self.remember(note)
            if "do you remember" in low or "show memory" in low:
                return self.read_memory()
            if "shutdown" in low or "restart" in low or "power off" in low:
                if self.confirm("This will affect your Windows session. Continue?"):
                    action = "shutdown /s /t 5" if "shutdown" in low or "power off" in low else "shutdown /r /t 5"
                    subprocess.Popen(action, shell=True)
                    return self.speak("The requested Windows action has been scheduled.")
                return self.speak("Cancelled. Your computer was not changed.")
            if "open notepad" in low:
                subprocess.Popen(["notepad.exe"])
                return self.speak("Notepad is open.")
            if "open calculator" in low:
                subprocess.Popen(["calc.exe"])
                return self.speak("Calculator is open.")
            return self.speak("I heard you, but I do not have a safe command for that yet. Say help to see supported commands.")
        except Exception as exc:
            self.emit(f"Command failed safely: {exc}", "ERROR")

    def wikipedia(self, term):
        if not requests or not term:
            return self.speak("Tell me which topic to look up, and make sure the requests package is installed.")
        response = requests.get("https://en.wikipedia.org/api/rest_v1/page/summary/" + quote_plus(term), timeout=10)
        if response.ok:
            extract = response.json().get("extract", "No summary found.")
            return self.speak(extract[:650])
        return self.speak("I could not find that topic on Wikipedia.")

    def define(self, word):
        if not requests or not word:
            return self.speak("Say define followed by a word.")
        response = requests.get("https://api.dictionaryapi.dev/api/v2/entries/en/" + quote_plus(word), timeout=10)
        if response.ok:
            definition = response.json()[0]["meanings"][0]["definitions"][0]["definition"]
            return self.speak(f"{word} means: {definition}")
        return self.speak(f"I could not find a definition for {word}.")

    def weather(self):
        if not requests:
            return self.speak("Weather needs the requests package.")
        response = requests.get("https://api.open-meteo.com/v1/forecast?latitude=28.6139&longitude=77.2090&current=temperature_2m,relative_humidity_2m,wind_speed_10m", timeout=10)
        if response.ok:
            current = response.json()["current"]
            return self.speak(f"New Delhi is {round(current['temperature_2m'])} degrees Celsius, humidity {round(current['relative_humidity_2m'])} percent, wind {round(current['wind_speed_10m'])} kilometres per hour.")
        return self.speak("The weather service is unavailable right now.")

    def screenshot(self):
        try:
            import pyautogui
            target = Path.home() / "Pictures" / f"jarvis_{dt.datetime.now():%Y%m%d_%H%M%S}.png"
            target.parent.mkdir(parents=True, exist_ok=True)
            pyautogui.screenshot().save(target)
            return self.speak(f"Screenshot saved to {target}.")
        except Exception as exc:
            return self.speak(f"Screenshot is unavailable: {exc}")

    def cpu(self):
        try:
            import psutil
            return self.speak(f"CPU usage is {round(psutil.cpu_percent())} percent.")
        except Exception as exc:
            return self.speak(f"CPU reporting is unavailable: {exc}")

    def remember(self, note):
        if not note:
            return self.speak("Tell me what you want me to remember.")
        MEMORY_FILE.write_text(note, encoding="utf-8")
        return self.speak("I will remember that locally on this computer.")

    def read_memory(self):
        note = MEMORY_FILE.read_text(encoding="utf-8").strip() if MEMORY_FILE.exists() else ""
        return self.speak("Your saved memory is: " + note if note else "You do not have any saved memory yet.")


class JarvisApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("J.A.R.V.I.S. — Windows 11 Desktop Assistant")
        self.root.geometry("1000x680")
        self.root.minsize(760, 540)
        self.root.configure(bg=BG)
        self.events = Queue()
        self.core = JarvisCore(self.log, self.ask_confirmation)
        self.build_ui()
        self.root.after(100, self.drain_events)
        self.log("Systems online. Face authentication is available from the button below.", "SYSTEM")

    def build_ui(self):
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)
        left = tk.Frame(self.root, bg="#061016", width=220)
        left.grid(row=0, column=0, sticky="nsew")
        left.grid_propagate(False)
        right = tk.Frame(self.root, bg=BG)
        right.grid(row=0, column=1, sticky="nsew", padx=26, pady=22)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(2, weight=1)
        tk.Label(left, text="◉", fg=CYAN, bg=left["bg"], font=("Segoe UI", 58)).pack(pady=(48, 6))
        tk.Label(left, text="J.A.R.V.I.S.", fg=TEXT, bg=left["bg"], font=("Segoe UI Semibold", 17)).pack()
        tk.Label(left, text="WINDOWS 11 EDITION", fg=MUTED, bg=left["bg"], font=("Consolas", 9)).pack(pady=(3, 60))
        self.status = tk.Label(left, text="● SYSTEM ONLINE", fg=CYAN, bg=left["bg"], font=("Consolas", 10))
        self.status.pack(pady=8)
        tk.Button(left, text="AUTHENTICATE FACE", command=self.face_auth, bg="#12303a", fg=CYAN, activebackground="#1a4b55", activeforeground=TEXT, relief="flat", padx=12, pady=10).pack(padx=25, pady=10, fill="x")
        self.voice_button = tk.Button(left, text="START VOICE LISTENER", command=self.toggle_voice, bg="#12303a", fg=CYAN, activebackground="#1a4b55", activeforeground=TEXT, relief="flat", padx=12, pady=10)
        self.voice_button.pack(padx=25, pady=4, fill="x")
        tk.Label(left, text="Voice commands and face matching run locally on your Windows PC. Internet is used only for online speech recognition and lookups.", wraplength=165, justify="left", fg=MUTED, bg=left["bg"], font=("Segoe UI", 9)).pack(side="bottom", padx=24, pady=25)
        tk.Label(right, text="COMMAND CONSOLE", fg=MUTED, bg=BG, font=("Consolas", 10)).grid(row=0, column=0, sticky="w")
        tk.Label(right, text="Talk to your assistant.", fg=TEXT, bg=BG, font=("Segoe UI Semibold", 25)).grid(row=1, column=0, sticky="w", pady=(5, 18))
        self.console = scrolledtext.ScrolledText(right, bg=PANEL, fg=TEXT, insertbackground=CYAN, relief="flat", borderwidth=0, font=("Consolas", 10), padx=15, pady=15, wrap="word")
        self.console.grid(row=2, column=0, sticky="nsew")
        self.console.tag_config("SYSTEM", foreground=CYAN); self.console.tag_config("J.A.R.V.I.S.", foreground=CYAN); self.console.tag_config("YOU", foreground=AMBER); self.console.tag_config("VOICE", foreground="#bba3ff"); self.console.tag_config("WARN", foreground=AMBER); self.console.tag_config("ERROR", foreground=RED)
        bottom = tk.Frame(right, bg=BG)
        bottom.grid(row=3, column=0, sticky="ew", pady=(16, 0)); bottom.columnconfigure(0, weight=1)
        self.command = tk.Entry(bottom, bg="#0a1820", fg=TEXT, insertbackground=CYAN, relief="flat", font=("Consolas", 11))
        self.command.grid(row=0, column=0, sticky="ew", ipady=12, padx=(0, 9))
        self.command.bind("<Return>", lambda _event: self.submit())
        tk.Button(bottom, text="SEND", command=self.submit, bg=CYAN, fg="#06201f", relief="flat", font=("Consolas", 10, "bold"), padx=18, pady=10).grid(row=0, column=1)
        tk.Label(right, text="Try: “what time is it”, “open youtube”, “search renewable energy”, “remember that my demo is ready”, or “authenticate my face”.", fg=MUTED, bg=BG, font=("Segoe UI", 9)).grid(row=4, column=0, sticky="w", pady=(10, 0))

    def log(self, text, tag="SYSTEM"):
        self.events.put((text, tag))

    def drain_events(self):
        try:
            while True:
                text, tag = self.events.get_nowait()
                self.console.insert("end", f"[{dt.datetime.now():%H:%M:%S}] {tag}: {text}\n\n", tag)
                self.console.see("end")
        except Empty:
            pass
        self.root.after(100, self.drain_events)

    def submit(self):
        value = self.command.get().strip()
        if value:
            self.command.delete(0, "end")
            threading.Thread(target=self.core.execute, args=(value,), daemon=True).start()

    def toggle_voice(self):
        if self.core.listening:
            self.core.stop_voice()
            self.voice_button.config(text="START VOICE LISTENER")
            self.status.config(text="● SYSTEM ONLINE", fg=CYAN)
        else:
            self.core.start_voice()
            self.voice_button.config(text="STOP VOICE LISTENER")
            self.status.config(text="● LISTENING", fg=AMBER)

    def ask_confirmation(self, message):
        result = [False]
        done = threading.Event()
        def show():
            result[0] = messagebox.askyesno("J.A.R.V.I.S. Confirmation", message, parent=self.root)
            done.set()
        self.root.after(0, show)
        done.wait()
        return result[0]

    def face_auth(self):
        threading.Thread(target=self._face_auth_worker, daemon=True).start()

    def _face_auth_worker(self):
        if cv2 is None:
            self.log("OpenCV is not installed. Install requirements-win11.txt first.", "WARN")
            return
        if not FACE_MODEL.exists() or not FACE_CASCADE.exists():
            self.log("Face model files are missing. Run the included training instructions first.", "WARN")
            return
        if not hasattr(cv2, "face"):
            self.log("OpenCV face module is missing. Install opencv-contrib-python, not only opencv-python.", "WARN")
            return
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(str(FACE_MODEL))
        cascade = cv2.CascadeClassifier(str(FACE_CASCADE))
        camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not camera.isOpened():
            self.log("Webcam could not be opened. Check Windows camera permissions.", "WARN")
            return
        self.log("Look at the camera. Press Q in the camera window to cancel.", "SYSTEM")
        authenticated = False
        started = time.time()
        while time.time() - started < 20:
            ok, frame = camera.read()
            if not ok:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = cascade.detectMultiScale(gray, 1.2, 5, minSize=(90, 90))
            for x, y, w, h in faces:
                label, confidence = recognizer.predict(gray[y:y+h, x:x+w])
                cv2.rectangle(frame, (x, y), (x+w, y+h), (97, 243, 229), 2)
                if confidence < 65:
                    authenticated = True
                    cv2.putText(frame, "AUTHENTICATED", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, .7, (97,243,229), 2)
            cv2.imshow("J.A.R.V.I.S. Face Authentication", frame)
            if authenticated or (cv2.waitKey(1) & 0xFF == ord("q")):
                break
        camera.release(); cv2.destroyAllWindows()
        self.log("Face authentication successful." if authenticated else "Face authentication failed or cancelled.", "SYSTEM" if authenticated else "WARN")

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.mainloop()

    def close(self):
        self.core.stop_voice()
        self.root.destroy()


if __name__ == "__main__":
    JarvisApp().run()
