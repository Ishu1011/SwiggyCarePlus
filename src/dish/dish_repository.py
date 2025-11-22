from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.dish.schema.table import Dish

class DishRepository:
    async def create(self, db: AsyncSession, **kwargs) -> Dish:
        d = Dish(**kwargs)
        db.add(d)
        await db.commit()
        await db.refresh(d)
        return d

    async def get_by_id(self, db: AsyncSession, dish_id: int):
        query = select(Dish).where(Dish.id == dish_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_restaurant(self, db: AsyncSession, restaurant_id: int):
        query = select(Dish).where(Dish.restaurant_id == restaurant_id)
        result = await db.execute(query)
        return result.scalars().all()

    async def list_all(self, db: AsyncSession, limit: int = 50, offset: int = 0):
        query = select(Dish).limit(limit).offset(offset)
        result = await db.execute(query)
        return result.scalars().all()
