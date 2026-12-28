from .db import SessionLocal, Chat, Turn, Base, engine as db_engine
from .schemas import TurnResult, TextIn
from . import safety, prompts, engine, llm, feedback

from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException, status, FastAPI, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
from openai import RateLimitError

Base.metadata.create_all(db_engine)
app = FastAPI(title="Speak with Margaret")
app.mount("/static", StaticFiles(directory="static"), name="static")

OPENING = "Oh, hello dear. Is it time for tea?"

@app.exception_handler(RateLimitError)
def rate_limited(request, exc):
    return JSONResponse({"detail": "Busy, wait a minute and try again."}, status_code=status.HTTP_429_TOO_MANY_REQUESTS)

@app.get("/")
def index():
    return FileResponse("static/index.html")

def active_chat(db: Session, chat_id: int):
    chat = db.get(Chat, chat_id)
    if not chat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    if chat.status != "active":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This session has finished")
    return chat

def stop_for_safety(db: Session, chat: Chat, text: str=None):
    chat.status = "stopped"
    if text:
        db.add(Turn(chat_id=chat.id, speaker="student", text=text))
    db.commit()
    return {"student_text": text, "reply": safety.MESSAGE, "stopped": True}

def history(db: Session, chat_id: int):
    return db.scalars(select(Turn).where(Turn.chat_id == chat_id).order_by(Turn.id)).all()

def handle_turn(chat_id: int, text: str, pace: str="normal"):
    with SessionLocal() as db:
        chat = active_chat(db, chat_id)
        if safety.phrase_hit(text):
            return stop_for_safety(db, chat, text)

        system = prompts.SYSTEM.format(
            mood=engine.mood(chat.trust, chat.agitation),
            facts="; ".join(chat.facts) or "nothing yet",
            pace=pace,
        )
        messages= [{"role": "system", "content": system}]
        for t in history(db, chat_id)[-10:]:
            role = "user" if t.speaker=="student" else "assistant"
            messages.append({"role": role, "content": t.text})
        messages.append({"role": "user", "content": text})

        result=llm.ask_json(messages, TurnResult)
        if result.student_distressed:
            return stop_for_safety(db, chat, text)

        chat.trust, chat.agitation = engine.update(chat.trust, chat.agitation, result)
        chat.facts = (chat.facts + result.facts_to_remember)[-15:]
        db.add(Turn(chat_id=chat_id, speaker="student", text=text, analysis=result.model_dump(exclude={"margaret_reply"})))
        db.add(Turn(chat_id=chat_id, speaker="margaret", text=result.margaret_reply))
        db.commit()
        return {"student_text": text, "reply": result.margaret_reply, "stopped": False}


@app.post("/sessions")
def start():
    with SessionLocal() as db:
        chat = Chat()
        db.add(chat)
        db.flush()
        db.add(Turn(chat_id=chat.id, speaker="margaret", text=OPENING))
        db.commit()
        return {"id": chat.id, "reply": OPENING, "trainer": None}

@app.post("/sessions/{chat_id}/turns/text")
def text_turn(chat_id: int, body: TextIn):
    return handle_turn(chat_id, body.text)

@app.post("/sessions/{chat_id}/turns/audio")
def audio_turn(
    chat_id: int, 
    audio: UploadFile = File(...), 
    duration: float = Form(0),
    interrupted: bool = Form(False),
):
    text = llm.transcribe(audio.filename, audio.file.read())
    if not text:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="I didn't catch that, try again"
        )
    words = len(text.split())
    fast = words >= 8 and duration > 0 and words / duration * 60 > 190
    notes = []
    if fast:
        notes.append("the student spoke very fast")
    if interrupted:
        notes.append("the student talked over you")
    return handle_turn(chat_id, text, ", ".join(notes) or "normal")

@app.post("/sessions/{chat_id}/help")
def help_now(chat_id: int):
    with SessionLocal() as db:
        return stop_for_safety(db, active_chat(db, chat_id))

@app.post("/sessions/{chat_id}/end")
def end(chat_id: int):
    with SessionLocal() as db:
        chat = db.get(Chat, chat_id)
        if not chat:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found",
            )
        turns = history(db, chat_id)
        if chat.status=="stopped" or not any(t.speaker=="student" for t in turns):
            return {"feedback": None}

        result = feedback.make_feedback(turns)
        return {"feedback": result}
        