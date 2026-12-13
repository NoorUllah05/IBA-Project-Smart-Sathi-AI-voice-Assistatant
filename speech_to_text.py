"""SmartSathi AI - Week 2 Day 2: speech-to-text"""
import glob
import os

import speech_recognition as sr


def speech_to_text(filename, language="en-US"):
    """Send a WAV file to Google's speech service and return the text."""
    recognizer = sr.Recognizer()
    with sr.AudioFile(filename) as source:
        audio = recognizer.record(source)      # read the whole file
    try:
        return recognizer.recognize_google(audio, language=language)
    except sr.UnknownValueError:
        return "Sorry, I could not understand the audio."
    except sr.RequestError:
        return "Speech service not reachable. Check your internet."


def main():
    files = glob.glob("recording_*.wav")
    if not files:
        print("No recording found. Record your voice first.")
        return
    latest = max(files, key=os.path.getmtime)
    choice = input("Language (1 = English, 2 = Urdu): ").strip()
    language = "ur-PK" if choice == "2" else "en-US"
    print("Converting", latest, "...")
    print("Text:", speech_to_text(latest, language))


if __name__ == "__main__":
    main()
