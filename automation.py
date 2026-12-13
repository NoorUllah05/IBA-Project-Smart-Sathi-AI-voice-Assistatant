"""Safe computer tasks. Only things listed here can ever run."""
import os
import subprocess
import webbrowser
from datetime import datetime
from urllib.parse import quote_plus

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
