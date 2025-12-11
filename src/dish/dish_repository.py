from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.dish.model.dto import DishWithIngredientsOut
from src.dish_ingredients.schema.table import DishIngredient
from src.dish.schema.table import Dish
from sqlalchemy.dialects.postgresql import insert
from src.canonical.schema.table import DishCanonicalMap
from sqlalchemy.orm import selectinload

class DishRepository:
    
    async def create_many(self, db: AsyncSession, dishes: list[dict]):
        result = await db.execute(
            insert(Dish).returning(Dish),
            dishes
        )
        rows = result.fetchall()
        await db.commit()
        return [row[0] for row in rows] 

    async def get_by_restaurant(self, db: AsyncSession, restaurant_id: int):
        query = (
            select(Dish)
            .options(selectinload(Dish.allergen_summary))
            .where(Dish.restaurant_id == restaurant_id)
        )
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get(self, db: AsyncSession, dish_id: int):
        query = (
            select(Dish)
            .options(
                selectinload(Dish.ingredients_rel),
                selectinload(Dish.allergen_summary)
            )
            .where(Dish.id == dish_id)
        )

        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def list_all(self, db: AsyncSession, limit: int = 50, offset: int = 0, is_veg: Optional[bool] = None):
        query = select(Dish).options(selectinload(Dish.allergen_summary))
        if is_veg is not None:
            query = query.where(Dish.is_veg == is_veg)
            
        query = query.limit(limit).offset(offset)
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
