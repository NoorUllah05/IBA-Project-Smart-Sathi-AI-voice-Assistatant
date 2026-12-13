"""SmartSathi AI - Day 1 to Day 3 in one file.
Member 2: Python Backend & AI.
"""
from datetime import datetime
from urllib.parse import quote_plus
from urllib.request import urlopen
import asyncio
import json
import os
import subprocess
import tempfile
import time
import webbrowser

# ===== CONFIG =====
try:
    from dotenv import load_dotenv
    load_dotenv()  # reads the .env file
except ImportError:
    pass

ASSISTANT_NAME = "SmartSathi AI"
TAGLINE = "Your Smart Digital Companion"
API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")

# To add a language later, add one line here
LANGUAGES = {
    "english": {"listen": "en-US", "voice": "en-US-AriaNeural"},
    "urdu": {"listen": "ur-PK", "voice": "ur-PK-UzmaNeural"},
}


# ===== AUTOMATION =====
APPS = {"notepad": "notepad.exe", "calculator": "calc.exe", "paint": "mspaint.exe"}
SITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://github.com",
}


def current_time():
    return "The time is " + datetime.now().strftime("%I:%M %p")


def current_date():
    return "Today is " + datetime.now().strftime("%A, %d %B %Y")


def open_app(name):
    if name not in APPS:
        return "I am not allowed to open that app yet."
    try:
        subprocess.Popen([APPS[name]])
        return f"Opening {name}."
    except OSError:
        return f"I could not open {name} on this computer."


def open_site(name):
    if name not in SITES:
        return "That website is not in my list yet."
    webbrowser.open(SITES[name])
    return f"Opening {name}."


def search_web(query):
    webbrowser.open("https://www.google.com/search?q=" + quote_plus(query))
    return f"Searching the web for {query}."


def lock_computer():
    if os.name != "nt":
        return "Locking works only on Windows."
    subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
    return "Computer locked."


# ===== SPEECH =====
def listen(language, seconds=6):
    """Record from the microphone and return the text, or None."""
    try:
        import sounddevice as sd
        import speech_recognition as sr

        rate = 16000
        print(f"🎤 Listening for {seconds} seconds...")
        with sd.RawInputStream(samplerate=rate, channels=1, dtype="int16") as mic:
            data, _ = mic.read(rate * seconds)
        print("⏳ Understanding...")
        audio = sr.AudioData(bytes(data), rate, 2)
        return sr.Recognizer().recognize_google(
            audio, language=LANGUAGES[language]["listen"])
    except Exception as error:
        print("[Voice input]", type(error).__name__, error or "speech not clear")
        return None


def speak(text, language):
    """Say the text aloud. Press Ctrl+C to stop speaking."""
    path = None
    try:
        import edge_tts
        import pygame

        # Urdu script needs the Urdu voice, whatever mode we are in
        if any("\u0600" <= c <= "\u06ff" for c in text):
            language = "urdu"
        handle, path = tempfile.mkstemp(suffix=".mp3")
        os.close(handle)
        voice = LANGUAGES[language]["voice"]
        asyncio.run(edge_tts.Communicate(text, voice).save(path))
        pygame.mixer.init()
        pygame.mixer.music.load(path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("(stopped speaking)")
    except Exception as error:
        print("[Voice output]", type(error).__name__, error)
    finally:
        try:
            import pygame
            pygame.mixer.quit()
        except ImportError:
            pass
        if path and os.path.exists(path):
            os.remove(path)


# ===== PROFILE_INFO =====
def ask_number(prompt, kind):
    while True:
        try:
            return kind(input(prompt))
        except ValueError:
            print("Please enter a number.")


def student_profile():
    info = {
        "Name": input("Enter your name: "),
        "Age": ask_number("Enter your age: ", int),
        "University": input("Enter your university name: "),
        "Department": input("Enter your department: "),
        "Marks": ask_number("Enter your marks: ", float),
        "Is Student": True,
    }
    print("\n===== STUDENT INFORMATION =====")
    for key, value in info.items():
        print(f"{key}: {value}  ({type(value).__name__})")
    return info["Name"]


# ===== GREETING (from the first version) =====
def get_greeting():
    """Greet the user according to the time of day."""
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return "Good morning"
    if 12 <= hour < 17:
        return "Good afternoon"
    return "Good evening"


# ===== TABLE (Day 3: for loop) =====
def times_table(number):
    lines = []
    for i in range(1, 11):
        lines.append(f"{number} x {i} = {number * i}")
    return "\n" + "\n".join(lines)


# ===== API (Day 5: HTTP request and JSON) =====
def github_info():
    url = "https://api.github.com/repos/python/cpython"
    try:
        with urlopen(url, timeout=10) as response:   # HTTP GET request
            data = json.load(response)               # JSON -> dictionary
        return (f"{data['full_name']} uses {data['language']} "
                f"and has {data['stargazers_count']} stars.")
    except OSError:
        return "I cannot reach GitHub right now."


# ===== BRAIN =====
PERSONALITY = (
    f"You are {ASSISTANT_NAME}, a friendly, helpful companion. "
    "Reply in the user's language (English, Urdu or Roman Urdu). "
    "Keep replies short because they are spoken aloud. "
    "If you are not sure, say so. If the words are unclear, ask again. "
    "Use a tool only when the user asks for that action."
)


def _tool(name, description, argument, choices=None):
    schema = {"type": "string"}
    if choices:
        schema["enum"] = list(choices)
    return {
        "type": "function", "name": name, "description": description,
        "parameters": {"type": "object", "properties": {argument: schema},
                       "required": [argument], "additionalProperties": False},
    }


TOOLS = [
    _tool("open_app", "Open an application", "name", APPS),
    _tool("open_site", "Open a website", "name", SITES),
    _tool("search_web", "Search the internet", "query"),
]
ACTIONS = {"open_app": open_app, "open_site": open_site,
           "search_web": search_web}


class Brain:
    def __init__(self):
        self.history = []  # conversation memory (cleared on exit)
        self.name = None
        self.client = None
        if API_KEY:
            from openai import OpenAI
            self.client = OpenAI(api_key=API_KEY, timeout=30)

    def reply(self, text):
        return self._local(text) or self._ask_ai(text)

    def _local(self, text):
        """Fast, free answers. Returns None if the AI should answer."""
        t = " ".join(text.lower().strip(" .?!۔؟").split())  # removes extra spaces

        command = t.replace("note pad", "notepad").replace("notepade", "notepad")
        for filler in ("could you ", "can you ", "please ", "the "):
            command = command.replace(filler, "")

        if t in ("hello", "hi", "salam", "slam", "assalam o alaikum", "السلام علیکم"):
            hello = get_greeting() if t in ("hello", "hi") else "Wa alaikum assalam"
            return f"{hello}, {self.name or 'friend'}! How can I help you?"
        if t.startswith("my name is "):
            self.name = t[len("my name is "):].title()
            return f"Nice to meet you, {self.name}!"
        if t in ("who are you", "what is your name", "ap kon ho", "tum kon ho"):
            return f"I am {ASSISTANT_NAME}, your smart digital companion."
        if t in ("time", "what time is it", "what is the time", "waqt",
                 "waqt kya hai", "waqt kia hai", "wakt kia hai", "وقت کیا ہے"):
            return current_time()
        if t in ("date", "what is the date", "what date is it", "what date it is",
                 "today's date", "tareekh", "tareekh kya hai", "tareekh kia hai",
                 "tareekh kai hai", "aaj ki tareekh", "آج کی تاریخ"):
            return current_date()
        if command.startswith("open "):
            target = command[5:]
            if target in APPS:
                return open_app(target)
            if target in SITES:
                return open_site(target)
        if t.startswith("table"):
            number = t.removeprefix("table").strip().removeprefix("of").strip()
            if number == "":
                return times_table(2)
            if number.isdecimal():
                return times_table(int(number))
        if t.startswith("search for "):
            return search_web(t[len("search for "):])
        if t == "github info":
            return github_info()
        if t == "help":
            return ("Try: salam, who are you, time, date, table of 5, "
                    "open notepad, open youtube, "
                    "search for Python, github info, my profile, urdu, english, voice, type, "
                    "lock computer, bye")
        return None

    def _ask_ai(self, text):
        if not self.client:
            return "I don't know that yet. Add an API key in .env to make me smarter."
        message = {"role": "user", "content": text}
        instructions = PERSONALITY
        if self.name:
            instructions += f" The user's name is {self.name}."
        try:
            response = self.client.responses.create(
                model=MODEL, instructions=instructions,
                input=self.history + [message], tools=TOOLS, store=False)
            results = []
            for item in response.output:
                if item.type == "function_call" and item.name in ACTIONS:
                    results.append(ACTIONS[item.name](**json.loads(item.arguments)))
            answer = " ".join(results) or response.output_text
            answer = answer or "Sorry, please say that again."
        except Exception as error:  # keep the assistant running
            print("[AI error]", type(error).__name__, error)
            return "I cannot reach my AI service right now."
        self.history += [message, {"role": "assistant", "content": answer}]
        self.history = self.history[-12:]  # keep the last 6 exchanges
        return answer


# ===== MAIN =====
EXIT_WORDS = ("bye", "exit", "quit", "stop", "khuda hafiz", "allah hafiz", "خدا حافظ", "اللہ حافظ")


def main():
    brain = Brain()
    language, voice_mode = "english", False
    question_count = 0
    history = []
    assistant_running = True
    print("=" * 45)
    print(f"  {get_greeting()}! WELCOME TO {ASSISTANT_NAME.upper()}")
    print("  Languages: English, Urdu (Roman Urdu)")
    print(f"  {TAGLINE}")
    print(f"  AI brain: {'ready' if brain.client else 'offline (no API key)'}")
    print("  Status:", "Running" if assistant_running else "Stopped")
    print("  Type 'help' for commands, 'voice' to talk")
    print("=" * 45)

    while True:
        try:
            if voice_mode:
                key = input("\nPress Enter and speak (or type a command): ")
                text = key or listen(language)
            else:
                text = input("\nYou: ")
            text = (text or "").strip()
            if not text:
                continue
            command = text.lower().strip(" .?!۔؟")
            if voice_mode:
                print("You:", text)

            if command in EXIT_WORDS:
                print("Allah Hafiz!")
                break
            if command in ("voice", "type"):
                voice_mode = command == "voice"
                answer = f"{command.title()} mode is on."
            elif command in LANGUAGES:
                language = command
                answer = f"Language set to {command}."
            elif command == "my profile":
                brain.name = student_profile()
                answer = f"Thank you, {brain.name}."
            elif command == "history":
                answer = "\n" + "\n".join(history) if history else "No history yet."
            elif command == "talk":
                import talk
                talk.main()
                answer = "Back to typing mode."
            elif command == "transcribe":
                import speech_to_text
                speech_to_text.main()
                answer = "Transcription finished."
            elif command == "record":
                import record_audio
                record_audio.main()
                answer = "Recording finished."
            elif command == "lock computer":
                if input("Are you sure? (yes/no): ").strip().lower() == "yes":
                    answer = lock_computer()
                else:
                    answer = "Cancelled."
            else:
                answer = brain.reply(text)

            history.append(text)
            question_count += 1
            print(f"{ASSISTANT_NAME}: {answer}")
            if voice_mode:
                speak(answer, language)
        except (KeyboardInterrupt, EOFError):
            print("\nAllah Hafiz!")
            break

    if question_count >= 3:
        print(f"We had a nice chat! You asked {question_count} questions.")


if __name__ == "__main__":
    main()
