from src.workers.kafka.producer import global_producer
from src.common.config import settings
from src.common.logger import get_logger

logger = get_logger(__name__)


class AllergenProducer:
    """
    Wrapper around global producer.
    Sends events to the allergen pipeline:
    → dish-ingredients-ready
    """

    async def publish_ingredients_ready(self, dish_id: int, ingredients: list):
        payload = {
            "dish_id": dish_id,
            "ingredients": ingredients
        }

        await global_producer.send(
            settings.KAFKA_DISH_ING_READY,   
            payload
        )

        logger.info(f"📤 Published ingredient-ready → dish_id={dish_id}")

allergen_producer = AllergenProducer()
