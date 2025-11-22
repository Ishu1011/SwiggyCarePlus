from fastapi import APIRouter
from src.common.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

@router.get("/health", summary="Liveness check")
async def health():
    logger.info("health check requested")
    return {"status": "ok"}
