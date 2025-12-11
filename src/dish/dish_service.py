import asyncio
from typing import Optional
from src.common.logger import get_logger
from sqlalchemy.ext.asyncio import AsyncSession

from src.dish.dish_repository import DishRepository
from src.dish.model.dto import DishCreate, DishOut, DishWithIngredientsOut
from src.workers.kafka.canonical_producer import canonical_producer

logger = get_logger(__name__)


class DishService:
    def __init__(self):
        self.repo = DishRepository()
        self.canonical_producer = canonical_producer  # shared singleton

    # async def create_dish(self, payload: DishCreate, db: AsyncSession):
    #     logger.info("Creating dish '%s' for restaurant %s",
    #                 payload.name, payload.restaurant_id)

    #     # 1️⃣ Save dish to DB
    #     new_dish = await self.repo.create(
    #         db, **payload.model_dump(exclude_unset=True)
    #     )

    #     await asyncio.sleep(0)     # forces event loop switch
    #     await asyncio.sleep(0.001) # tiny safety buffer

    #     # 2️⃣ Publish to Kafka
    #     try:
    #         await self.canonical_producer.publish(
    #             dish_id=new_dish.id,
    #             raw_name=new_dish.name
    #         )
    #     except Exception:
    #         logger.exception("Failed to publish dish to canonical-normalize Kafka topic")

        # return {}
    
    async def create_multiple_dishes(self, db, dish_list):
        dishes_to_insert = [dish.model_dump() for dish in dish_list]

        created = await self.repo.create_many(db, dishes_to_insert)
        await db.commit()
        await asyncio.sleep(0)     # forces event loop switch
        await asyncio.sleep(0.001) # tiny safety buffer

        for dish in created:
            await self.canonical_producer.publish(
                dish_id=dish.id,
                raw_name=dish.name
            )

        return {}
    
    async def get_dish(self, dish_id: int, db: AsyncSession):
        dish = await self.repo.get(db, dish_id)
        if not dish:
            return None
        return self._serialize_with_ingredients(dish)

    async def list_dishes(self, db: AsyncSession, limit: int = 50, offset: int = 0, is_veg: Optional[bool] = None):
        dishes = await self.repo.list_all(db, limit=limit, offset=offset, is_veg=is_veg)
        return [self._serialize(d) for d in dishes]

    async def list_by_restaurant(self, restaurant_id: int, db: AsyncSession):
        dishes = await self.repo.get_by_restaurant(db, restaurant_id)
        return [self._serialize(d) for d in dishes]

    def _serialize(self, dish):
        return DishOut(
            id=dish.id,
            restaurant_id=dish.restaurant_id,
            name=dish.name,
            description=dish.description,
            rating=dish.rating,
            price=dish.price,
            image_url=dish.image_url,
            is_active=dish.is_active,
            allergen_summary=(
                dish.allergen_summary.summary
                if dish.allergen_summary else None
            )
        )
    def _serialize_with_ingredients(self, dish):
        return DishWithIngredientsOut(
            id=dish.id,
            restaurant_id=dish.restaurant_id,
            name=dish.name,
            description=dish.description,
            rating=dish.rating,
            price=dish.price,
            image_url=dish.image_url,
            is_active=dish.is_active,
            allergen_summary=(
                dish.allergen_summary.summary
                if dish.allergen_summary else None
            ),
            ingredients=(
                dish.ingredients_rel.ingredients
                if dish.ingredients_rel else None
            )
        )