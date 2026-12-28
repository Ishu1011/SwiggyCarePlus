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
    RETRY_BATCH_SIZE: int = int(os.getenv("RETRY_BATCH_SIZE", "2"))

    KAFKA_BROKER: str = os.getenv("KAFKA_BROKER", "localhost:9092")
    KAFKA_SECURITY_PROTOCOL: str = os.getenv("KAFKA_SECURITY_PROTOCOL", "PLAINTEXT")
    KAFKA_SASL_MECHANISM: str = os.getenv("KAFKA_SASL_MECHANISM", "PLAIN")
    KAFKA_USERNAME: str = os.getenv("KAFKA_USERNAME", "")
    KAFKA_PASSWORD: str = os.getenv("KAFKA_PASSWORD", "")
    KAFKA_CA_FILE: str = os.getenv("KAFKA_CA_FILE", "")
    KAFKA_CERT_FILE: str = os.getenv("KAFKA_CERT_FILE", "")
    KAFKA_KEY_FILE: str = os.getenv("KAFKA_KEY_FILE", "")
    ADMIN_API_KEY: str = os.getenv("ADMIN_API_KEY", "")
    KAFKA_DISH_TOPIC: str = os.getenv("KAFKA_DISH_TOPIC", "dishes")
    KAFKA_DISH_RETRY_TOPIC: str = os.getenv("KAFKA_DISH_RETRY_TOPIC", "dish.ingredients.retry")
    KAFKA_DISH_DEAD_TOPIC: str = os.getenv("KAFKA_DISH_DEAD_TOPIC", "dish.ingredients.dead")

    KAFKA_DISH_ING_READY: str = os.getenv("KAFKA_DISH_ING_READY", "dish-ingredients-ready")
    KAFKA_DISH_ALLERGEN_UPDATED: str = os.getenv("KAFKA_DISH_ALLERGEN_UPDATED", "dish-allergen-updated")
    KAFKA_CANONICAL_NORMALIZE: str = os.getenv("KAFKA_CANONICAL_NORMALIZE", "normalize-dish-name")
    NORMALIZE_BATCH_SIZE: int = int(os.getenv("NORMALIZE_BATCH_SIZE", "6"))
    NORMALIZE_BATCH_WAIT: int = int(os.getenv("NORMALIZE_BATCH_WAIT", "20"))
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "your-secret-key")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))


settings = Settings()
