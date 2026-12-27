from openai import OpenAI
from .config import settings
from pydantic import BaseModel, ValidationError

client = OpenAI(api_key=settings.GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

def ask_json(messages: list[dict], schema: type[BaseModel]):
    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=settings.CHAT_MODEL,
                messages=messages,
                response_format={"type": "json_object"},
                reasoning_effort="low",
                max_completion_tokens=1500,
            )

            return schema.model_validate_json(response.choices[0].message.content)
        except ValidationError:
            if attempt==1:
                raise

def transcribe(filename: str, data: bytes) -> str:
    response = client.audio.transcriptions.create(
        model=settings.STT_MODEL,
        file=(filename, data),
        language="en",
    )

    return response.text.strip()