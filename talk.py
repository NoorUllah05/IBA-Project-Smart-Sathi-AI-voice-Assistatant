"""SmartSathi AI - talk in English or Urdu, get the answer in the same language"""
import speech_recognition as sr

from record_audio import RATE, record
from smartsathi_week1 import Brain, current_date, current_time, speak

CODES = {"english": "en-US", "urdu": "ur-PK"}


def recognize(audio, code):
    """Return (text, confidence) for one language."""
    result = sr.Recognizer().recognize_google(audio, language=code, show_all=True)
    if not result:
        return "", 0.0
    best = result["alternative"][0]
    return best["transcript"], best.get("confidence", 0.0)


def detect(audio):
    """Try both languages and keep the one Google is more sure about."""
    english, english_score = recognize(audio, CODES["english"])
    urdu, urdu_score = recognize(audio, CODES["urdu"])
    if urdu and (not english or urdu_score > english_score):
        return urdu, "urdu"
    return english, "english"


def language_request(text):
    """Did the user ask for a particular answer language?"""
    t = text.lower()
    asking = any(w in t for w in ("speak", "answer", "reply", "in ", "mein",
                                  "میں", "بولو", "بولیں", "جواب"))
    if "automatic" in t or "آٹومیٹک" in t:
        return "auto"
    if asking and any(w in t for w in ("english", "انگلش", "انگریزی")):
        return "english"
    if asking and any(w in t for w in ("urdu", "اردو")):
        return "urdu"
    return None


def answer(brain, text, language):
    urdu = language == "urdu"
    t = text.lower().strip(" ?.!۔؟")
    words = set(t.split())
    if urdu and "میرا نام" in t:
        name = t.split("میرا نام")[1].split(" ہے")[0].strip()
        greeting = "وعلیکم السلام! " if "السلام" in t else ""
        return f"{greeting}آپ سے مل کر خوشی ہوئی، {name}!"
        return ("وعلیکم السلام! میں آپ کی کیا مدد کر سکتا ہوں؟" if urdu
                else "Hello! How can I help you?")
    if "who are you" in t or "کون ہو" in t or "کون ہیں" in t:
        return ("میں سمارٹ ساتھی ہوں، آپ کا ڈیجیٹل ساتھی۔" if urdu
                else "I am SmartSathi AI, your smart digital companion.")
    if words & {"time", "وقت", "ٹائم"}:
        now = current_time()
        return "ابھی وقت ہے " + now.replace("The time is ", "") if urdu else now
    if words & {"date", "تاریخ"}:
        today = current_date()
        return "آج کی تاریخ ہے " + today.replace("Today is ", "") if urdu else today
    if brain.client:  # an API key lets the AI answer anything
        return brain._ask_ai(f"{text} (Reply in {language}.)")
    if urdu:
        return "معاف کیجیے، مجھے ابھی اس کا جواب نہیں آتا۔"
    return brain.reply(text)


def main():
    brain = Brain()
    chosen = None  # None means: follow the speaker's language
    while input("\nPress Enter to speak (q to quit): ").lower() not in ("q", "bye", "exit"):
        audio = sr.AudioData(record(5), RATE, 2)
        try:
            text, spoken = detect(audio)
        except sr.RequestError:
            print("Speech service not reachable. Check your internet.")
            continue
        if not text:
            print("Sorry, I could not understand. Please try again.")
            continue
        print("You:", text)
        request = language_request(text)
        if request:
            chosen = None if request == "auto" else request
            language = chosen or spoken
            reply = "ٹھیک ہے۔" if language == "urdu" else "Okay."
        else:
            language = chosen or spoken
            reply = answer(brain, text, language)
        print("SmartSathi:", reply)
        speak(reply, language)


if __name__ == "__main__":
    main()