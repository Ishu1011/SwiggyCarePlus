from src.workers.kafka.retriable_dish_producer import retry_producer, dead_producer
import asyncio
import json
from aiokafka import AIOKafkaConsumer
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import AsyncSessionLocal
from src.common.config import settings
from src.common.logger import get_logger

from src.workers.kafka.batcher import DishBatcher
from src.detection.pipeline.llm_client import LLMClient
from src.dish_ingredients.dish_ingredients_service import DishIngredientsService
from src.workers.kafka.allergen_producer import allergen_producer

logger = get_logger(__name__)

async def process_dish_batch(dishes):
    logger.info(f"🧠 LLM processing batch of {len(dishes)} dishes")

    results = await llm.extract_multiple_safe(dishes)  
    # extract_multiple_safe → returns list like:
    # [{success: True, dish_id: 123, ingredients: [...]}, {success: False, dish_id: 456}]

    for result in results:
        dish_id = result["dish_id"]

        if result["success"]:
            logger.info(f"✨ LLM success dish={dish_id}")
            await save_to_db_and_publish_allergens(result)
            continue

        # Failed → push to retry topic
        await retry_producer.send({
            "dish_id": dish_id,
            "dish_payload": result["input"],
        })
        logger.warning(f"⚠️ LLM failed for dish={dish_id}, sent to retry topic")
