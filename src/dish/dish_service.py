from src.common.logger import get_logger
from sqlalchemy.ext.asyncio import AsyncSession
from src.dish.dish_repository import DishRepository
from src.dish.model.dto import DishCreate

logger = get_logger(__name__)

class DishService:
    def __init__(self):
        self.repo = DishRepository()

    async def create_dish(self, payload: DishCreate, db: AsyncSession):
        logger.info("Creating dish '%s' for restaurant %s", payload.name, payload.restaurant_id)
        data = payload.dict(exclude_unset=True)
        return await self.repo.create(db, **data)

    async def get_dish(self, dish_id: int, db: AsyncSession):
        return await self.repo.get_by_id(db, dish_id)

    async def list_dishes(self, db: AsyncSession, limit: int = 50, offset: int = 0):
        return await self.repo.list_all(db, limit=limit, offset=offset)

    async def list_by_restaurant(self, restaurant_id: int, db: AsyncSession):
        return await self.repo.get_by_restaurant(db, restaurant_id)
