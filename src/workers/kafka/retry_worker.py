from src.workers.kafka.security import kafka_options
import json
import asyncio
from aiokafka import AIOKafkaConsumer

from src.common.logger import get_logger
from src.common.config import settings
from src.db.session import AsyncSessionLocal

from src.detection.pipeline.llm_client import LLMClient
from src.dish_ingredients.dish_ingredients_service import DishIngredientsService
from src.workers.kafka.allergen_producer import allergen_producer
from src.workers.kafka.dead_producer import dead_producer

logger = get_logger(__name__)


class RetryWorker:
    def __init__(self):
        self.consumer = AIOKafkaConsumer(
            settings.KAFKA_DISH_RETRY_TOPIC,
            **kafka_options(),
            group_id="dish-ingredient-retry",
            enable_auto_commit=True
        )

        self.llm = LLMClient()
        self.ing_service = DishIngredientsService()
        self.batch_size = settings.RETRY_BATCH_SIZE  
        self.queue = asyncio.Queue()

    async def start(self):
        await self.consumer.start()
        logger.info("♻ RetryWorker started")

        asyncio.create_task(self.worker_loop())

        async for msg in self.consumer:
            await self.queue.put(json.loads(msg.value))

    async def worker_loop(self):
        """Batch dishes and process 4 at a time."""
        while True:
            batch = []

            try:
                # Wait for up to batch_size dishes (max wait = 1 sec)
                while len(batch) < self.batch_size:
                    item = await asyncio.wait_for(self.queue.get(), timeout=1)
                    batch.append(item)

            except asyncio.TimeoutError:
                pass  # proceed with whatever we have

            if not batch:
                continue

            asyncio.create_task(self.process_retry_batch(batch))

    async def process_retry_batch(self, batch):
        logger.info(f"♻ RetryWorker: Processing batch of {len(batch)} dishes")

        # Prepare inputs
        inputs = [b.get("payload", b) for b in batch]

        # ---------- LLM CALL ----------
        try:
            results = await self.llm.extract_multiple(inputs)
        except Exception:
            logger.exception("💀 Retry LLM FAILED for entire batch — discarding all dishes")

            for original in batch:
                await dead_producer.publish_dead(original)

            return

        # ---------- PROCESS PER DISH ----------
        async with AsyncSessionLocal() as db:
            for original, result in zip(batch, results):
                dish_id = original["dish_id"]

                if not result.get("ingredients"):
                    logger.error(f"💀 RetryWorker: dish={dish_id} FAILED → DEAD topic")
                    await dead_producer.publish_dead(original)
                    continue

                # SUCCESS → Save and publish allergen message
                ingredients = result["ingredients"]

                try:
                    await self.ing_service.store_ingredients(
                        dish_id=dish_id,
                        ingredients=ingredients,
                        db=db
                    )
                    logger.info(f"♻ Retry success → saved dish={dish_id}")
                except Exception:
                    logger.exception(f"💀 Retry DB save failed dish={dish_id}")
                    await dead_producer.publish_dead(original)
                    continue

                await allergen_producer.publish_ingredients_ready(
                    dish_id=dish_id,
                    ingredients=ingredients
                )
                logger.info(f"📤 RetryWorker sent allergen event dish={dish_id}")
