"""Decides: is this a simple command, or a question for the AI?"""
import json

import automation
import config

PERSONALITY = (
    f"You are {config.ASSISTANT_NAME}, a friendly, helpful companion. "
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
    _tool("open_app", "Open an application", "name", automation.APPS),
    _tool("open_site", "Open a website", "name", automation.SITES),
    _tool("search_web", "Search the internet", "query"),
]
ACTIONS = {"open_app": automation.open_app, "open_site": automation.open_site,
           "search_web": automation.search_web}


class Brain:
    def __init__(self):
        self.history = []  # conversation memory (cleared on exit)
        self.name = None
        self.client = None
        if config.API_KEY:
            from openai import OpenAI
            self.client = OpenAI(api_key=config.API_KEY, timeout=30)

    def reply(self, text):
        return self._local(text) or self._ask_ai(text)

    def _local(self, text):
        """Fast, free answers. Returns None if the AI should answer."""
        t = text.lower().strip(" .?!۔؟")

        # Remove polite words and fix common spellings
        command = t.replace("note pad", "notepad").replace("notepade", "notepad")
        for filler in ("could you ", "can you ", "please ", "the "):
            command = command.replace(filler, "")

        if t in ("hello", "hi", "salam", "assalam o alaikum", "السلام علیکم"):
            return f"Wa alaikum assalam, {self.name or 'friend'}! How can I help?"
        if t.startswith("my name is "):
            self.name = t[len("my name is "):].title()
            return f"Nice to meet you, {self.name}!"
        if t in ("time", "what time is it", "what is the time", "waqt kya hai", "وقت کیا ہے"):
            return automation.current_time()
        if t in ("date", "what is the date", "today's date", "aaj ki tareekh", "آج کی تاریخ"):
            return automation.current_date()
        if command.startswith("open "):
            target = command[5:]
            if target in automation.APPS:
                return automation.open_app(target)
            if target in automation.SITES:
                return automation.open_site(target)
        if t.startswith("search for "):
            return automation.search_web(t[len("search for "):])
        if t == "help":
            return ("Try: salam, time, date, open notepad, open youtube, "
                    "search for Python, my profile, urdu, english, voice, type, "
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
                model=config.MODEL, instructions=instructions,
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