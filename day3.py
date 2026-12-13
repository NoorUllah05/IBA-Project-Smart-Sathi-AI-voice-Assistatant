"""SmartSathi AI - Day 3: Conditions and Loops"""
from datetime import datetime

EXIT_WORDS = ["bye", "exit", "quit", "khuda hafiz"]


def get_smart_response(question):
    """Choose a reply using if, elif and else."""
    words = question.split()

    if question in ["hi", "hello", "salam", "assalam o alaikum"]:
        hour = datetime.now().hour
        if hour < 12:                      # comparison operator <
            greeting = "Good morning"
        elif hour < 17:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"
        return greeting + "! How can I help you?"
    elif "who are you" in question or "your name" in question:
        return "I am SmartSathi AI, your smart digital companion."
    elif "date" in words or "tareekh" in words:
        return "Today is " + datetime.now().strftime("%A, %d %B %Y")
    elif "time" in words or "waqt" in words:
        return "The time is " + datetime.now().strftime("%I:%M %p")
    elif question.startswith("table"):
        text = question.replace("table", "").replace("of", "").strip()
        table = int(text) if text.isdecimal() else 2   # default is 2
        lines = []
        for number in range(1, 11):        # for loop
            lines.append(f"{table} x {number} = {table * number}")
        return "\n" + "\n".join(lines)
    elif question == "help":               # comparison operator ==
        return "Try: salam, who are you, date, time, table of 5, bye"
    else:
        return "I don't understand this yet. I am still learning!"


def main():
    print("=== SmartSathi AI ===")
    print("Try: salam, who are you, date, time, table of 5, help, bye")
    count = 0

    while True:                            # while loop
        question = input("\nYou: ").lower().strip(" ?.!")

        if question == "":
            print("SmartSathi: Please type something.")
            continue
        if question in EXIT_WORDS:
            break

        count += 1
        print("SmartSathi:", get_smart_response(question))

    if count >= 3:                         # comparison operator >=
        print(f"\nWe had a nice chat! You asked {count} questions.")
    print("Allah Hafiz!")


if __name__ == "__main__":
    main()