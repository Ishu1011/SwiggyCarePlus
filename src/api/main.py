from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.common.logger import get_logger
from src.common.config import settings
from src.api.routers.health import router as health_router

logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting (ENV=%s)", settings.ENV)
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
