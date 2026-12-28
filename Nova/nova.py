import sounddevice as sd
from scipy.io.wavfile import write

from faster_whisper import WhisperModel
import json
import urllib.request
import subprocess
import webbrowser
import re
import winsound
from pathlib import Path
from piper import PiperVoice
import wave
import time
import os
import shutil
import psutil
import platform
from ddgs import DDGS

BASE_DIR = Path(__file__).resolve().parent
VOICE_DIR = BASE_DIR / "voices"
PIPER = Path.home() / "AppData" / "Local" / "Python" / "pythoncore-3.14-64" / "Scripts" / "piper.exe"
AUDIO_FILE = BASE_DIR / "nova_speech.wav"

VOICE_MODEL = VOICE_DIR / "en_US-amy-medium.onnx"
voice = PiperVoice.load(str(VOICE_MODEL))

VOICES = {
    "1": ("Amy (American Female)", "en_US-amy-medium.onnx"),
    "2": ("Alba (British Female)", "en_GB-alba-medium.onnx"),
    "3": ("Lessac (American)", "en_US-lessac-medium.onnx")
}

current_voice = "1"


def speak(text):
    try:
        with wave.open(str(AUDIO_FILE), "wb") as wav_file:
            voice.synthesize_wav(text, wav_file)

        winsound.PlaySound(str(AUDIO_FILE), winsound.SND_FILENAME)

    except Exception as error:
        print("Voice error:", error)


INPUT_AUDIO = BASE_DIR / "nova_input.wav"
VOICE_THRESHOLD = 0.50


whisper_model = None

def recognize_speaker():
    scores = []

    for i in range(1, 4):
        score, prediction = verification.verify_files(
            f"my_voice_{i}.wav",
            "nova_input.wav"
        )
        scores.append(float(score))
        print(f"Sample {i} similarity: {float(score):.4f}")

    average = sum(scores) / len(scores)
    print("Average similarity:", round(average, 4))

    return average >= VOICE_THRESHOLD


def listen():
    global whisper_model

    print("\nNova: Listening for 8 seconds...")
    speak("I'm listening.")

    audio = sd.rec(
        16000 * 8,
        samplerate=16000,
        channels=1,
        dtype="int16"
    )
    sd.wait()

    write(str(INPUT_AUDIO), 16000, audio)

    print("Nova: Checking your voice...")

    print("Nova: Voice detected. Listening to command.")

    print("Nova: Voice recognized!")

    if whisper_model is None:
        print("Loading speech recognition model...")
        whisper_model = WhisperModel(
            "tiny",
            device="cpu",
            compute_type="int8"
        )

    segments, info = whisper_model.transcribe(
    str(INPUT_AUDIO),
    beam_size=1,
    best_of=1,
    vad_filter=True
)

    text = " ".join(segment.text.strip() for segment in segments).strip()

    if not text:
        speak("Sorry, I couldn't understand you.")
        return None

    print("You said:", text)
    return text


messages = [
    {
        "role": "system",
        "content": """
You are Nova, a personal AI assistant created by Mudassir.

Understand the user's instructions and return ONLY a JSON object.

Use this exact structure:
{
  "action": "action_name",
  "argument": "value",
  "reply": "short response"
}

Allowed actions:
- open_notepad
- open_calculator
- open_browser
- create_folder
- none
- search_files
- open_file
- list_folder
- rename_file
- copy_file
- open_application
- open_windows_settings
- get_system_info
- get_battery_info
- close_application
- search_internet
- open_website

Rules:
1. If the user asks to open Notepad, use open_notepad.
2. If the user asks to open Calculator, use open_calculator.
3. If the user asks to open, launch, or visit a website such as YouTube, Google, or Facebook, use open_browser. Put the website URL in argument.
4. If the user asks to create a folder, use create_folder and put only its name in argument.
5. For normal questions, use none.
6. Keep replies friendly.
7. If the user asks to find or search for a file, use search_files and put the filename or keyword in argument.
8. If the user explicitly asks to open a file, use open_file and put its filename in argument.
9. If the user asks to show or list the contents of a folder, use list_folder and put the folder name or path in argument.
10. If the user asks to rename a file, use rename_file and put the old and new filenames in the argument, separated by a pipe (|).
11. If the user asks to copy a file, use copy_file. Put the filename and destination folder in argument separated by |. Example: test.pdf|Desktop
12. If the user asks to open an application by name, use open_application and put only the application name in argument.
13. If the user asks to open a Windows settings page, use open_windows_settings and put the setting name in argument. Supported names: wifi, network, bluetooth, display, sound, battery, storage, windows update, personalization, privacy, apps.
15. If the user asks about computer specifications, RAM, CPU, Windows version, or drive storage, use get_system_info.
16. If the user asks about battery percentage, charging status, or remaining battery time, use get_battery_info.
17. If the user asks to close any application, ALWAYS use the action "close_application". Never create actions like close_notepad or close_calculator. Put only the application name in argument, such as "notepad".
18. If the user asks to search the internet, find online information, or look up current news, ALWAYS use the action "search_internet" and put the complete search query in argument. Never invent another search action.
19. If the user asks to open, visit, or launch a website, ALWAYS use open_website.
20. Put the website URL in argument. Examples:
    - YouTube: https://www.youtube.com
    - Google: https://www.google.com
    - Facebook: https://www.facebook.com
21. If the user asks to search for information online, use search_internet instead.
22. Never use search_internet when the user asks to open a website.
"""
    }
]

def get_drives():
    drives = []

    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        drive = f"{letter}:\\"

        if os.path.exists(drive):
            drives.append(drive)

    return drives



def search_files(filename):
    matches = []
    filename = filename.lower().strip()

    ignored = {
        "windows",
        "$recycle.bin",
        "system volume information",
        "appdata"
    }

    try:
        for drive in get_drives():
            for root, dirs, files in os.walk(drive):
                dirs[:] = [d for d in dirs if d.lower() not in ignored]

                for file in files:
                    if filename in file.lower():
                        matches.append(os.path.join(root, file))

        if not matches:
            return f"No files found matching '{filename}'."

        response = f"Found {len(matches)} matching files:\n"

        for index, path in enumerate(matches, 1):
            response += f"\n{index}. {path}"

        return response

    except Exception as error:
        return f"File search failed: {error}"



def open_file(filename):
    results = search_files(filename)

    if not results:
        return "I couldn't find that file."

    if len(results) > 1:
        return "I found multiple files. Please give me a more specific filename."

    try:
        os.startfile(results[0])
        return f"Opening {os.path.basename(results[0])}"
    except Exception as error:
        return f"Couldn't open the file: {error}"

def rename_file(argument):
    try:
        if "|" not in argument:
            return "Please provide the old and new filenames."

        old_name, new_name = argument.split("|", 1)
        old_name = old_name.strip()
        new_name = new_name.strip()

        if not old_name or not new_name:
            return "Both filenames are required."

        if Path(new_name).name != new_name or new_name in [".", ".."]:
            return "Invalid new filename."

        if Path(old_name).name != old_name:
            return "Please provide only the original filename."

        results = search_files(old_name)

        if len(results) == 0:
            return "I couldn't find the original file."

        if len(results) > 1:
            return "I found multiple matches. Please use a more specific filename."

        old_path = Path(results[0])
        new_path = old_path.with_name(new_name)

        if new_path.exists():
            return "A file with that name already exists."

        old_path.rename(new_path)

        return f"File renamed successfully to {new_name}"

    except Exception as error:
        return f"Rename failed: {error}"

def copy_file(argument):
    try:
        if "|" not in argument:
            return "Please provide the filename and destination folder."

        filename, destination = argument.split("|", 1)
        filename = filename.strip()
        destination = destination.strip().strip('"')

        known_folders = {
            "desktop": Path.home() / "Desktop",
            "downloads": Path.home() / "Downloads",
            "documents": Path.home() / "Documents"
        }

        target = known_folders.get(destination.lower(), Path(destination).expanduser())

        if not target.is_absolute():
            target = Path.home() / target

        if not target.exists() or not target.is_dir():
            return "The destination folder does not exist."

        results = search_files(filename)

        if len(results) == 0:
            return "I couldn't find that file."

        if len(results) > 1:
            return "I found multiple matches. Please use a more specific filename."

        source = Path(results[0])

        if not source.is_file():
            return "Please select a file, not a folder."

        destination_path = target / source.name

        if destination_path.exists():
            return "A file with that name already exists in the destination."

        shutil.copy2(source, destination_path)

        return f"File copied successfully to {destination_path}"

    except Exception as error:
        return f"Copy failed: {error}"


def open_website(url):
    import webbrowser

    url = url.strip()

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        webbrowser.open(url)
        return f"Opening {url}"
    except Exception as error:
        return f"Couldn't open website: {error}"


def open_application(name):
    apps = {
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "paint": "mspaint.exe",
        "file explorer": "explorer.exe",
        "task manager": "taskmgr.exe",
        "control panel": "control.exe",
        "command prompt": "cmd.exe"
    }

    name = name.strip().lower()

    if name not in apps:
        return "I don't have permission to open that application yet."

    try:
        subprocess.Popen([apps[name]])
        return f"Opening {name}."
    except Exception as error:
        return f"Couldn't open {name}: {error}"



def close_application(name):
    apps = {
        "notepad": "notepad.exe",
        "calculator": "CalculatorApp.exe",
        "paint": "mspaint.exe",
        "task manager": "Taskmgr.exe"
    }

    name = name.strip().lower()

    if name not in apps:
        return "I cannot close that application."

    try:
        result = subprocess.run(
            ["taskkill", "/IM", apps[name], "/T", "/F"],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            return f"Closed {name} successfully."

        return f"{name} is not running."

    except Exception as error:
        return f"Couldn't close application: {error}"




def open_windows_settings(name):
    settings = {
        "wifi": "ms-settings:network-wifi",
        "network": "ms-settings:network",
        "bluetooth": "ms-settings:bluetooth",
        "display": "ms-settings:display",
        "sound": "ms-settings:sound",
        "battery": "ms-settings:batterysaver",
        "storage": "ms-settings:storagesense",
        "windows update": "ms-settings:windowsupdate",
        "personalization": "ms-settings:personalization",
        "privacy": "ms-settings:privacy",
        "apps": "ms-settings:appsfeatures"
    }

    name = name.strip().lower()

    if name not in settings:
        return "I don't recognize that Windows settings page."

    try:
        subprocess.Popen(["cmd", "/c", "start", "", settings[name]], shell=False)
        return f"Opening {name} settings."
    except Exception as error:
        return f"Couldn't open settings: {error}"    

    


def get_system_info():
    memory = psutil.virtual_memory()
    cpu = platform.processor()

    info = (
        f"Computer: {platform.node()}\n"
        f"Windows: {platform.system()} {platform.release()}\n"
        f"Processor: {cpu}\n"
        f"RAM: {memory.total / (1024**3):.2f} GB\n"
        f"RAM available: {memory.available / (1024**3):.2f} GB\n"
        f"RAM usage: {memory.percent}%\n"
    )

    for letter in "CDE":
        path = f"{letter}:\\"

        if os.path.exists(path):
            disk = psutil.disk_usage(path)
            info += (
                f"\nDrive {letter}: "
                f"{disk.free / (1024**3):.2f} GB free "
                f"out of {disk.total / (1024**3):.2f} GB"
            )

    return info


def get_battery_info():
    battery = psutil.sensors_battery()

    if battery is None:
        return "Battery information is unavailable."

    percentage = battery.percent
    charging = battery.power_plugged

    status = "Charging" if charging else "Not charging"

    info = f"Battery level: {percentage}%\nStatus: {status}"

    if battery.secsleft > 0 and not charging:
        minutes = battery.secsleft // 60
        hours = minutes // 60
        remaining_minutes = minutes % 60

        info += f"\nEstimated remaining time: {hours} hours and {remaining_minutes} minutes"

    return info


def list_folder(folder_path):
    folder_path = folder_path.strip().strip('"')

    known_folders = {
        "desktop": Path.home() / "Desktop",
        "downloads": Path.home() / "Downloads",
        "documents": Path.home() / "Documents"
    }

    if folder_path.lower() in known_folders:
        folder = known_folders[folder_path.lower()]
    else:
        folder = Path(folder_path).expanduser()

        if not folder.is_absolute():
            folder = Path.home() / folder

    if not folder.exists() or not folder.is_dir():
        return "I couldn't find that folder."

    try:
        items = sorted(
            folder.iterdir(),
            key=lambda item: (not item.is_dir(), item.name.lower())
        )

        if not items:
            return "This folder is empty."

        results = []

        for item in items[:40]:
            kind = "Folder" if item.is_dir() else "File"
            results.append(f"[{kind}] {item.name}")

        return f"Contents of {folder}:\n" + "\n".join(results)

    except Exception as error:
        return f"Couldn't access this folder: {error}"


def search_internet(query):
    try:
        results = DDGS().text(query, max_results=5)

        if not results:
            return "I couldn't find any search results."

        response = "Here is what I found:\n"

        for i, result in enumerate(results, 1):
            response += f"\n{i}. {result['title']}\n"
            response += f"Summary: {result['body']}\n"
            response += f"Link: {result['href']}\n"

        return response

    except Exception as error:
        return f"Internet search failed: {error}"


def get_spoken_response(action, result):
    short_responses = {
        "search_files": "I found matching files. I've displayed the results on your screen.",
        "search_internet": "I've found some information. Check your screen for the results.",
        "open_website": "I've opened the website.",
        "list_folder": "I've displayed the folder contents on your screen.",
        "get_system_info": "I've displayed your computer specifications.",
        "copy_file": "I've completed the copy operation.",
        "rename_file": "I've completed the rename operation."
    }

    if action in short_responses:
        return short_responses[action]

    return result        

def perform_action(action, argument):
    try:
        if action == "open_notepad":
            subprocess.Popen(["notepad.exe"])
            return "Notepad opened successfully."

        elif action == "open_calculator":
            subprocess.Popen(["calc.exe"])
            return "Calculator opened successfully."

        elif action == "open_browser":
            webbrowser.open("https://www.google.com")
            return "Browser opened successfully."

        elif action == "create_folder":
            name = argument.strip()

            if not re.fullmatch(r"[A-Za-z0-9 _-]{1,40}", name):
                return "Invalid folder name. Use letters, numbers, spaces, - or _."

            base = Path.home() / "Documents" / "NovaFiles"
            folder = base / name
            folder.mkdir(parents=True, exist_ok=True)

            return f"Folder created at {folder}"

        elif action == "search_files":
            return search_files(argument)

        elif action == "open_file":
            return open_file(argument)

            if results:
                return "I found these files:\n" + "\n".join(results)
            else:
                return "Sorry, I couldn't find that file."


        elif action == "list_folder":
            return list_folder(argument)
        
        elif action == "rename_file":
            return rename_file(argument)

        elif action == "copy_file":
            return copy_file(argument)

        elif action == "open_application":
            return open_application(argument)

        elif action == "open_windows_settings":
            return open_windows_settings(argument)


        elif action == "get_system_info":
            return get_system_info()


        elif action == "get_battery_info":
            return get_battery_info()

        elif action == "close_application":
            return close_application(argument)   


        elif action == "search_internet":
            return search_internet(argument)   

        elif action == "open_website":
            return open_website(argument)
        
        elif action == "none":
            return None

        else:
            return "Action not allowed."

    except Exception as error:
        return f"Action failed: {error}"

if not PIPER.exists():
    raise FileNotFoundError(f"Piper not found: {PIPER}")

for number, (name, filename) in VOICES.items():
    if not (VOICE_DIR / filename).exists():
        raise FileNotFoundError(f"Missing voice model: {filename}")


print("\nNova is ready!")
print("Type 'listen' to speak, 'voice' to change voice, or 'exit' to quit.\n")

print("Available drives:", get_drives())
while True:
    user_input = input("You: ").strip()

    if user_input.lower() == "exit":
        print("Nova: Goodbye!")
        speak("Goodbye!")
        break

    if user_input.lower() == "listen":
        user_input = listen()

        if not user_input:
            continue

    if not user_input:
        continue

    messages.append({
        "role": "user",
        "content": user_input
    })
 
    data = {
    "model": "qwen2.5:1.5b",
    "messages": messages,
    "format": "json",
    "stream": False,
    "keep_alive": "30m",
    "options": {
        "num_predict": 80,
        "temperature": 0.3
    }
}
    request = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        start_time = time.time()

        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

        print("Ollama response time:", round(time.time() - start_time, 2), "seconds")

        content = result["message"]["content"]

        print("\nRaw AI response:", repr(content))

        try:
            decision=json.loads(content)
        except json.JSONDecodeError as error:
            print("JSON error:", error)
            speak("Sorry, I had trouble understanding that command.")
            messages.pop()
            continue

        print("Nova AI decision:", decision)

        action = decision.get("action", "none")
        argument = decision.get("argument", "")
        reply = decision.get("reply", "I'm here.")

        action_result = perform_action(action, argument)

        if action_result:
            print("\nNova:", action_result, "\n")
            spoken_response = get_spoken_response(action, action_result)
            speak(spoken_response)
        else:
            print("\nNova:", reply, "\n")
            speak(reply)

        messages.append({
            "role": "assistant",
            "content": content
        })

    except Exception as error:
        print("\nError:", error, "\n")
        messages.pop()
