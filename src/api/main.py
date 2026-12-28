from contextlib import asynccontextmanager
import asyncio
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.common.logger import get_logger
from src.common.config import settings

from src.api.routers.health import router as health_router
from src.user.user_router import user_router
from src.restaurant.restaurant_router import restaurant_router
from src.dish.dish_router import dish_router
from src.detection.detection_router import detection_router
from src.chatbot.chatbot_router import chat_router

from src.db.init_db import init_db

from src.workers.kafka.dish_consumer import DishConsumer
from src.workers.kafka.retry_worker import RetryWorker
from src.workers.kafka.producer import global_producer as kafka_producer
from src.workers.kafka.allergen_consumer import AllergenSummaryConsumer
from src.workers.kafka.canoncial_consumer import CanonicalNormalizeConsumer


logger = get_logger(__name__)

# Workers


# Background task handles (to cancel on shutdown)
BACKGROUND_TASKS = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting (ENV=%s)", settings.ENV)

    if settings.ENV != "development" and settings.JWT_SECRET_KEY == "your-secret-key":
        raise RuntimeError("Configure a unique JWT_SECRET_KEY before deployment")
    await init_db()
    dish_consumer = DishConsumer()
    retry_worker = RetryWorker()
    canonical_worker = CanonicalNormalizeConsumer()
    allergen_worker = AllergenSummaryConsumer()

    try:
        await kafka_producer.start()
        logger.info("🔥 Kafka Producer started")
    except Exception:
        logger.exception("❌ Producer failed to start")

    BACKGROUND_TASKS.append(asyncio.create_task(canonical_worker.start()))
    logger.info("📦 Canonical Normalization Worker started")

    BACKGROUND_TASKS.append(asyncio.create_task(dish_consumer.start()))
    logger.info("🚀 Dish Consumer Worker started")

    BACKGROUND_TASKS.append(asyncio.create_task(retry_worker.start()))
    logger.info("♻ Retry Worker started")

    BACKGROUND_TASKS.append(asyncio.create_task(allergen_worker.start()))
    logger.info("🌿 Allergen Summary Worker started")

    if os.getenv("SEED_DEMO_ALLERGENS") == "1":
        from src.db.seed_demo_allergens import enqueue_demo_allergens
        BACKGROUND_TASKS.append(asyncio.create_task(enqueue_demo_allergens(canonical_worker, dish_consumer, allergen_worker)))

    yield

    logger.info("🔻 Application shutting down…")

    for task in BACKGROUND_TASKS:
        task.cancel()

    logger.info("🛑 Background workers cancelled")

    try:
        await kafka_producer.stop()
        logger.info("🛑 Kafka Producer stopped")
    except Exception:
        logger.exception("❌ Error stopping Kafka producer")

    logger.info("🔻 Shutdown complete")


app = FastAPI(
    title="Allergen Detection Service",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip().rstrip("/") for origin in os.getenv("CORS_ORIGINS", "http://localhost:8080").split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


original_openapi = app.openapi

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    schema = original_openapi()
    schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }

    app.openapi_schema = schema
    return app.openapi_schema


app.include_router(health_router, prefix="/api", tags=["health"])
app.include_router(user_router, prefix="/api/user", tags=["users"])
app.include_router(restaurant_router, prefix="/api/restaurants", tags=["restaurants"])
app.include_router(dish_router, prefix="/api/dishes", tags=["dishes"])
app.include_router(detection_router, prefix="/api/detection", tags=["detection"])
app.include_router(chat_router, prefix="/api/chatbot", tags=["chatbot"])
custom_openapi()
