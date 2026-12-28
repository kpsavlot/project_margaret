from typing import Literal
from pydantic import BaseModel, Field

class TurnResult(BaseModel):
    student_distressed: bool
    manner: Literal["patient", "neutral", "rushed", "forceful"]
    asked_consent: bool
    offered_choice: bool
    facts_to_remember: list[str] = []
    margaret_reply: str

class TextIn(BaseModel):
    text: str = Field(min_length=1, max_length=1000)

class Section(BaseModel):
    strength: str
    improvement: str

class Feedback(BaseModel):
    communication: Section
    consent: Section
    dignity: Section