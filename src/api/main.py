from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.detection.detection_router import detection_router
from src.dish.dish_router import dish_router
from src.restaurant.restaurant_router import restaurant_router
from src.common.logger import get_logger
from src.common.config import settings
from src.api.routers.health import router as health_router
from src.user.user_router import user_router
from src.db.init_db import init_db

logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting (ENV=%s)", settings.ENV)
    await init_db()
    yield
    logger.info("Application shutting down")

app = FastAPI(
    title="Allergen Detection Service",
    description="API for user management, restaurant ingestion, dish processing, and allergen detection",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.include_router(health_router, prefix="/api", tags=["health"])
app.include_router(user_router, prefix="/api/user", tags=["users"])
app.include_router(restaurant_router, prefix="/api/restaurants", tags=["restaurants"])
app.include_router(dish_router, prefix="/api/dishes", tags=["dishes"])
app.include_router(detection_router, prefix="/api/detection", tags=["detection"])