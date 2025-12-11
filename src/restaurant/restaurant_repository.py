from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import AsyncSession
from src.restaurant.schema.table import Restaurant

class RestaurantRepository:
    async def create_many(self, db: AsyncSession, restaurants: list[dict]):
            await db.execute(
                insert(Restaurant),
                restaurants
            )
            await db.commit()
            return {}
    
    async def get_by_id(self, db: AsyncSession, restaurant_id: int) -> Restaurant | None:
        query = select(Restaurant).where(Restaurant.id == restaurant_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_name(self, db: AsyncSession, name: str) -> Restaurant | None:
        query = select(Restaurant).where(Restaurant.name == name)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def list_all(self, db: AsyncSession, limit: int = 50, offset: int = 0):
        query = select(Restaurant).limit(limit).offset(offset)
        result = await db.execute(query)
        return result.scalars().all()
