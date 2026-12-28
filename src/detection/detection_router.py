from src.authentication.admin import require_admin
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.session import AsyncSessionLocal
from src.detection.model.dto import BatchDetectionRequest, BatchDetectionResponse, DishExtractionResult, DishItem
from src.detection.detection_service import DetectionService

detection_router = APIRouter()
service = DetectionService()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

@detection_router.post("/batch", response_model=BatchDetectionResponse, dependencies=[Depends(require_admin)])
async def detect_batch(payload: BatchDetectionRequest, db: AsyncSession = Depends(get_db)):
    return await service.detect_batch(payload, db)

@detection_router.post("/single", response_model=DishExtractionResult, dependencies=[Depends(require_admin)])
async def detect_single(payload: DishItem, db: AsyncSession = Depends(get_db)):
    return await service.detect_single(payload, db)

@detection_router.post("/test-llm-call", dependencies=[Depends(require_admin)])
async def test_llm_call(prompt: str):
    await service.testing_llm_call(prompt)
