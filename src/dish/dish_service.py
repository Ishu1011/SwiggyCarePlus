import asyncio
from src.common.logger import get_logger
from sqlalchemy.ext.asyncio import AsyncSession

from src.dish.dish_repository import DishRepository
from src.dish.model.dto import DishCreate
from src.workers.kafka.canonical_producer import canonical_producer

logger = get_logger(__name__)


class DishService:
    def __init__(self):
        self.repo = DishRepository()
        self.canonical_producer = canonical_producer  # shared singleton

    async def create_dish(self, payload: DishCreate, db: AsyncSession):
        logger.info("Creating dish '%s' for restaurant %s",
                    payload.name, payload.restaurant_id)

        # 1️⃣ Save dish to DB
        new_dish = await self.repo.create(
            db, **payload.model_dump(exclude_unset=True)
        )

        await asyncio.sleep(0)     # forces event loop switch
        await asyncio.sleep(0.001) # tiny safety buffer

        # 2️⃣ Publish to Kafka
        try:
            await self.canonical_producer.publish(
                dish_id=new_dish.id,
                raw_name=new_dish.name
            )
        except Exception:
            logger.exception("Failed to publish dish to canonical-normalize Kafka topic")

        return new_dish

    async def get_dish(self, dish_id: int, db: AsyncSession):
        return await self.repo.get_by_id(db, dish_id)

    async def list_dishes(self, db: AsyncSession, limit: int = 50, offset: int = 0):
        return await self.repo.list_all(db, limit=limit, offset=offset)

    async def list_by_restaurant(self, restaurant_id: int, db: AsyncSession):
        return await self.repo.get_by_restaurant(db, restaurant_id)
