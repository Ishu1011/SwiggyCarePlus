from sqlalchemy.ext.asyncio import AsyncSession
from src.common.logger import get_logger
from src.detection.model.dto import (
    BatchDetectionRequest,
    BatchDetectionResponse,
    DishExtractionResult,
    DishItem,
    IngredientScore
)
from src.detection.pipeline.llm_client import LLMClient
from src.dish_ingredients.dish_ingredients_service import DishIngredientsService

logger = get_logger(__name__)

class DetectionService:
    def __init__(self):
        self.llm = LLMClient()
        self.ingredients_service = DishIngredientsService()

    async def detect_batch(self, payload: BatchDetectionRequest, db: AsyncSession):
        logger.info("Batch detection triggered for %d dishes", len(payload.dishes))

        dish_dicts = [dish.model_dump() for dish in payload.dishes]

        results = await self.llm.extract_multiple(dish_dicts)

        final_results = []

        for result in results:
            dish_id = result["dish_id"]
            dish_name = result["dish_name"]
            ingredients = result["ingredients"]

            # Store each dish's ingredients
            await self.ingredients_service.store_ingredients(
                dish_id=dish_id,
                ingredients=ingredients,
                db=db
            )

            final_results.append(
                DishExtractionResult(
                    dish_id=dish_id,
                    dish_name=dish_name,
                    extracted_ingredients=[IngredientScore(**i) for i in ingredients]
                )
            )

        return BatchDetectionResponse(
                results=[r.model_dump() for r in final_results]
            )

    
    async def detect_single(self, dish: DishItem, db: AsyncSession):
        logger.info("Single dish test extraction for: %s", dish.dish_name)
        # await self.llm._llm_testing_call(dish.dish_name)
        
        # Convert single dish to dict for LLM
        dish_dict = dish.model_dump()

        # Prepare batch format since model expects list
        results = await self.llm.extract_multiple([dish_dict])
        result = results[0]

        ingredients = result["ingredients"]

        # Save result to DB
        await self.ingredients_service.store_ingredients(
            dish_id=dish.dish_id,
            ingredients=ingredients,
            db=db
        )

        return DishExtractionResult(
            dish_id=dish.dish_id,
            dish_name=dish.dish_name,
            extracted_ingredients=[IngredientScore(**i) for i in ingredients]
        )
