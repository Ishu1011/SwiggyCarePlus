from src.common.logger import get_logger
from sqlalchemy.ext.asyncio import AsyncSession
from src.restaurant.restaurant_repository import RestaurantRepository
from src.restaurant.model.dto import RestaurantCreate

logger = get_logger(__name__)

class RestaurantService:
    def __init__(self):
        self.repo = RestaurantRepository()

    async def create_restaurant(self, payload: RestaurantCreate, db: AsyncSession):
        logger.info("Creating restaurant: %s", payload.name)
        existing = await self.repo.get_by_name(db, payload.name)
        if existing:
            raise ValueError("Restaurant with this name already exists")
        data = payload.dict(exclude_unset=True)
        return await self.repo.create(db, **data)

    async def get_restaurant(self, restaurant_id: int, db: AsyncSession):
        return await self.repo.get_by_id(db, restaurant_id)

    async def list_restaurants(self, db: AsyncSession, limit: int = 50, offset: int = 0):
        return await self.repo.list_all(db, limit=limit, offset=offset)
