# Speak with Margaret

A voice role-play prototype for care students. The student talks with Margaret, a fictional 82-year-old resident with mild memory loss who is reluctant to have a shower.

## Features
- Push-to-talk voice input and spoken replies
- Margaret stays in character and uses earlier parts of the conversation
- Her mood changes with how the student treats her
- Steps out of character if the student appears distressed, and points to a trainer
- Short end-of-session feedback on communication, consent and dignity

## Tech stack
Python, FastAPI, Pydantic, SQLAlchemy (SQLite), plain HTML/JavaScript, Groq (LLM and Whisper), browser speech synthesis.

## How it works
1. The browser records audio with `MediaRecorder`.
2. Whisper turns it into text.
3. A phrase check looks for distress.
4. The LLM returns JSON (manner, consent, choice, distress, Margaret's reply), validated by Pydantic.
5. Python updates her `trust` and `agitation` scores, which shape the next reply.
6. The browser reads the reply aloud.

Keeping the scores in Python makes the effect of each behaviour predictable and testable. The LLM still classifies the behaviour and writes the words, so replies vary.

## Setup
Requires Python 3.10+, a Groq API key, a microphone and a modern browser.

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env`:

```
GROQ_API_KEY=your_key_here
CHAT_MODEL=openai/gpt-oss-120b
STT_MODEL=whisper-large-v3-turbo
TRAINER_CONTACT=Trainer name and contact
```

## Run
```
uvicorn app.main:app --reload
```
Open http://localhost:8000, click **Start**, then hold **Hold to talk** while speaking.

## API
| Method | Path | Purpose |
|---|---|---|
| POST | `/sessions` | Start a session |
| POST | `/sessions/{chat_id}/turns/text` | Text turn (testing) |
| POST | `/sessions/{chat_id}/turns/audio` | Voice turn |
| POST | `/sessions/{chat_id}/help` | Stop and get help |
| POST | `/sessions/{chat_id}/end` | End and get feedback |

## Project structure
```
app/     main, config, db, schemas, prompts, llm, engine, safety, feedback
static/  index.html, app.js
tests/   test_logic.py
```

## Tests
```
python -m pytest
```

## Limitations
- Manner is judged mainly from words, not tone of voice.
- Distress detection can miss things or trigger wrongly. It does not replace a trainer.
- Audio and text are sent to Groq. Do not use real names or resident details.
- Transcripts are stored in a local SQLite file. There is no login, so this is for local demo use.
- Not a clinical or formal assessment tool.
