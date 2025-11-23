import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    ENV: str = os.getenv("ENV", "development")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./local.db")
    APP_NAME: str = os.getenv("APP_NAME", "allergen_service")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    LLM_BASE_URL: str = os.getenv("LLM_API_URL", "")
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_MODEL_NAME: str = os.getenv("LLM_MODEL_NAME", "gpt-4o-mini") 
    LLM_BATCH_SIZE: int = int(os.getenv("LLM_BATCH_SIZE", "4"))
    LLM_BATCH_WAIT: int = int(os.getenv("LLM_BATCH_WAIT", "6"))

    KAFKA_BROKER: str = os.getenv("KAFKA_BROKER", "localhost:9092")
    KAFKA_DISH_TOPIC: str = os.getenv("KAFKA_DISH_TOPIC", "dishes")


settings = Settings()
