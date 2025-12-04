from src.detection.pipeline.llm_client import LLMClient
from src.common.logger import get_logger
from src.workers.kafka.dish_producer import DishProducer
from src.detection.model.dto import DishItem

logger = get_logger(__name__)

class DetectionService:
    def __init__(self):
        self.producer = DishProducer()
        self.pipeline = LLMClient()

    async def detect_single(self, dish: DishItem):
        logger.info("Publishing single dish to Kafka for async extraction")

        await self.producer.publish_dish(dish.model_dump())

        return {"status": "accepted", "dish_id": dish.dish_id}

    async def detect_batch(self, payload):
        count = len(payload.dishes)
        logger.info("Publishing batch of %d dishes to Kafka", count)

        for dish in payload.dishes:
            await self.producer.publish_dish(dish.model_dump())

        return {"status": "accepted", "count": count}

    async def testing_llm_call(self, prompt: str):
        logger.info("Testing LLM call")
        # This is a placeholder for actual LLM call testing logic
        await self.pipeline._llm_testing_call(str)