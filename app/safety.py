from .config import settings

PHRASES = [
    "i can't do this", "i cannot do this", "i need to stop", "i want to stop",
    "stop the exercise", "this is too much", "i'm going to cry", "i'm crying",
    "panic attack", "i can't breathe", "i want to die", "hurt myself",
]

MESSAGE = (
    "I'm stepping out of the role-play. I'm not Margaret now, I'm a computer program. "
    "It sounds like this may be difficult for you, and it's fine to stop. "
    f"Please speak to {settings.TRAINER_CONTACT}. "
    "If you are in immediate danger, call your local emergency number."
)

def phrase_hit(text: str):
    clean = text.lower().lower().replace("\u2019", "'")
    return any(p in clean for p in PHRASES)