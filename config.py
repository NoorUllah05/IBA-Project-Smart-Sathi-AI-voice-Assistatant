"""All settings in one place."""
import os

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
