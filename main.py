"""SmartSathi AI - start here. Member 2: Python Backend & AI."""
import automation
import config
from brain import Brain
from profile_info import student_profile
from speech import listen, speak

EXIT_WORDS = ("bye", "exit", "stop", "khuda hafiz", "allah hafiz", "خدا حافظ", "اللہ حافظ")


def main():
    brain = Brain()
    language, voice_mode = "english", False
    print("=" * 45)
    print(f"  WELCOME TO {config.ASSISTANT_NAME.upper()}")
    print(f"  {config.TAGLINE}")
    print(f"  AI brain: {'ready' if brain.client else 'offline (no API key)'}")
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
            elif command in config.LANGUAGES:
                language = command
                answer = f"Language set to {command}."
            elif command == "my profile":
                brain.name = student_profile()
                answer = f"Thank you, {brain.name}."
            elif command == "lock computer":
                if input("Are you sure? (yes/no): ").strip().lower() == "yes":
                    answer = automation.lock_computer()
                else:
                    answer = "Cancelled."
            else:
                answer = brain.reply(text)

            print(f"{config.ASSISTANT_NAME}: {answer}")
            if voice_mode:
                speak(answer, language)
        except (KeyboardInterrupt, EOFError):
            print("\nAllah Hafiz!")
            break


if __name__ == "__main__":
    main()
