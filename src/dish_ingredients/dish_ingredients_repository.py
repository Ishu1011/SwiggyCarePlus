from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from src.dish_ingredients.schema.table import DishIngredient

class DishIngredientsRepository:

    async def upsert_ingredients(self, db: AsyncSession, *, dish_id: int, ingredients: list):
        # Check if record exists
        q = select(DishIngredient).where(DishIngredient.dish_id == dish_id)
        existing = await db.execute(q)
        existing = existing.scalar_one_or_none()

        if existing:
            # update JSONB
            stmt = (
                update(DishIngredient)
                .where(DishIngredient.dish_id == dish_id)
                .values(ingredients=ingredients)
            )
            await db.execute(stmt)
            await db.commit()
            return existing

        # create new row
        obj = DishIngredient(dish_id=dish_id, ingredients=ingredients)
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def get_by_dish(self, db: AsyncSession, dish_id: int):
        query = select(DishIngredient).where(DishIngredient.dish_id == dish_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()
