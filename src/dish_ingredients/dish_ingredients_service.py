from src.common.logger import get_logger
from sqlalchemy.ext.asyncio import AsyncSession
from src.dish_ingredients.dish_ingredients_repository import DishIngredientsRepository

logger = get_logger(__name__)

class DishIngredientsService:
    def __init__(self):
        self.repo = DishIngredientsRepository()

    async def store_ingredients(self, dish_id: int, ingredients: list, db: AsyncSession):
        logger.info("Saving JSONB ingredients for dish %s", dish_id)

        # ingredients should already be list of dicts like:
        # [{"ingredient": "milk", "probability": 0.92}, ...]

        return await self.repo.upsert_ingredients(
            db, dish_id=dish_id, ingredients=ingredients
        )

    async def get_ingredients_for_dish(self, dish_id: int, db: AsyncSession):
        row = await self.repo.get_by_dish(db, dish_id)
        return row or None
    
    async def get_ingredients_by_canonical(self, canonical_id: int, db: AsyncSession):
        return await self.repo.get_by_canonical(db, canonical_id)
