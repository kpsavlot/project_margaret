from typing import Literal
from pydantic import BaseModel, Field

class TurnResult(BaseModel):
    student_distressed: bool = Field(..., description="Whether the student is distressed or not")
    manner: Literal["patient", "neutral", "rushed", "forceful"]
    asked_consent: bool = Field(..., description="Whether the student was asked for consent or not")
    offered_choice: bool = Field(..., description="Whether the student was offered a choice or not")
    facts_to_remember: list[str] = Field(..., description="List of facts to remember from the conversation", default=list)
    margaret_reply: str

class TextIn(BaseModel):
    text: str = Field(min_length=1, max_length=1000)

class Section(BaseModel):
    stregth: str
    improvement: str

class Feedback(BaseModel):
    communication: Section
    consent: Section
    dignity: Section