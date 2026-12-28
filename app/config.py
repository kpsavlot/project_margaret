from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    GROQ_API_KEY: str
    CHAT_MODEL: str = "openai/gpt-oss-120b"
    STT_MODEL: str = "whisper-large-v3-turbo"
    TRAINER_CONTACT: str = "Your trainer"

settings = Settings()