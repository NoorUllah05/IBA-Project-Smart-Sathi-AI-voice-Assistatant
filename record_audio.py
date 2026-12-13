"""SmartSathi AI - Week 2 Day 1: record your voice and save it as WAV"""
import wave
from datetime import datetime

import sounddevice as sd

RATE = 16000
SECONDS = 5


def record(seconds):
    """Capture sound from the microphone."""
    print(f"Recording for {seconds} seconds... speak now!")
    with sd.RawInputStream(samplerate=RATE, channels=1, dtype="int16") as mic:
        data, _ = mic.read(RATE * seconds)
    print("Recording finished.")
    return bytes(data)


def save_wav(filename, data):
    """Save the sound as a WAV file."""
    with wave.open(filename, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes(data)


def main():
    input("Press Enter to start recording...")
    try:
        data = record(SECONDS)
    except sd.PortAudioError as error:
        print("Microphone problem:", error)
        return
    filename = datetime.now().strftime("recording_%H%M%S.wav")
    save_wav(filename, data)
    print("Saved:", filename)
    import winsound
    winsound.PlaySound(filename, winsound.SND_FILENAME)


if __name__ == "__main__":
    main()
