"""Microphone (speech to text) and speaker (text to speech)."""
import asyncio
import os
import tempfile
import time

import config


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
            audio, language=config.LANGUAGES[language]["listen"])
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
        voice = config.LANGUAGES[language]["voice"]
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
