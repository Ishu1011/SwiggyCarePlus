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
    title=settings.APP_NAME,
    lifespan=lifespan
)

app.include_router(health_router, prefix="/api", tags=["health"])
