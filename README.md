# IBA-Project-Smart-Sathi-AI-voice-Assistatant
SmartSathi AI is an intelligent personal voice assistant designed to help users with daily tasks through AI, voice commands, and Urdu &amp; English language support. Built with Python, with a focus on AI automation and accessibility.
# SmartSathi AI
**Your Smart Digital Companion**

A Python voice and text assistant, being built as the backend of an
ESP32-S3 AI voice assistant project.

## Features
- Greetings, time and date, with some Roman Urdu commands
- Multiplication tables and a student profile
- Opens selected apps and websites, and searches the web
- English and Urdu voice input and output (needs internet)
- GitHub project information through an API (`github info`)
- Optional AI answers with an OpenAI API key

## Setup (Windows)
Run these in the project folder:

```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python smartsathi_week1.py
```

For AI answers, copy `.env.example` to `.env` and add your API key.

## Example commands
`salam`, `who are you`, `time`, `date`, `table of 5`, `my profile`,
`open notepad`, `github info`, `help`, `bye`

## Security
- The API key is kept in `.env`, which is not uploaded to GitHub.
- Only listed apps and websites can be opened.
- Locking the computer asks for confirmation.

## Status
Typed commands and voice input work. AI answers have not been tested yet.

## Future plans
- Connect the ESP32-S3 hardware
- Add a FastAPI backend

## My role
Member 2: Python Backend and AI Developer
