from contextlib import asynccontextmanager
import asyncio
import os
from fastapi import FastAPI

from src.common.logger import get_logger
from src.common.config import settings

from src.api.routers.health import router as health_router
from src.user.user_router import user_router
from src.restaurant.restaurant_router import restaurant_router
from src.dish.dish_router import dish_router
from src.detection.detection_router import detection_router

from src.db.init_db import init_db
from src.workers.kafka.dish_consumer import DishConsumer
from src.workers.kafka.producer import global_producer as kafka_producer
from src.workers.kafka.allergen_consumer import AllergenSummaryConsumer
from src.workers.kafka.canoncial_consumer import CanonicalNormalizeConsumer


logger = get_logger(__name__)

consumer = DishConsumer()
canonical_worker = CanonicalNormalizeConsumer()
allergen_worker = AllergenSummaryConsumer()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting (ENV=%s)", settings.ENV)

    await init_db()

    try:
        await kafka_producer.start()
        logger.info("🔥 Kafka Producer started")
    except Exception:
        logger.exception("Producer failed to start")

    asyncio.create_task(canonical_worker.start())
    logger.info("📦 Canonical Normalization Worker started")

    task = asyncio.create_task(consumer.start())
    logger.info("🚀 Dish Worker started")

    asyncio.create_task(allergen_worker.start())
    logger.info("🌿 Allergen Summary Worker started")

    yield

    logger.info("App shutting down…")

    try:
        await consumer.stop()
        logger.info("Consumer stopped")
        await allergen_worker.stop()
        logger.info("🛑 Allergen Summary Worker stopped")
    except Exception:
        logger.exception("Error stopping consumer")

    try:
        await kafka_producer.stop()
        logger.info("🛑 Kafka Producer stopped")
    except Exception:
        logger.exception("Error stopping producer")

    # ensure consumer task is fully cancelled
    task.cancel()
    logger.info("🛑 Kafka Consumer stopped")


app = FastAPI(
    title="Allergen Detection Service",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(health_router, prefix="/api", tags=["health"])
app.include_router(user_router, prefix="/api/user", tags=["users"])
app.include_router(restaurant_router, prefix="/api/restaurants", tags=["restaurants"])
app.include_router(dish_router, prefix="/api/dishes", tags=["dishes"])
app.include_router(detection_router, prefix="/api/detection", tags=["detection"])
