from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.dish.schema.table import Dish
from sqlalchemy.dialects.postgresql import insert
from src.canonical.schema.table import DishCanonicalMap

class DishRepository:
    async def create(self, db: AsyncSession, **kwargs) -> Dish:
        d = Dish(**kwargs)
        db.add(d)
        await db.flush()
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
    
    async def map_to_canonical(self, db: AsyncSession, dish_id: int, canonical_id: int, raw_hash: str):
        stmt = insert(DishCanonicalMap).values(
            dish_id=dish_id,
            canonical_id=canonical_id,
            raw_hash=raw_hash
        ).on_conflict_do_nothing()

        await db.execute(stmt)
        await db.commit()
