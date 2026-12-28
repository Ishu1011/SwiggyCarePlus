from src.workers.kafka.security import kafka_options
import asyncio
import json
from aiokafka import AIOKafkaConsumer

from src.db.session import AsyncSessionLocal
from src.common.config import settings
from src.common.logger import get_logger

from src.detection.pipeline.llm_client import LLMClient
from src.dish_ingredients.dish_ingredients_service import DishIngredientsService
from src.workers.kafka.allergen_producer import allergen_producer
from src.workers.kafka.retry_producer import retry_producer
from src.workers.kafka.dead_producer import dead_producer

logger = get_logger(__name__)


class DishConsumer:
    def __init__(self):
        self.consumer = AIOKafkaConsumer(
            settings.KAFKA_DISH_TOPIC,
            **kafka_options(),
            group_id="dish-ingredient-extractor",
            enable_auto_commit=True,
            heartbeat_interval_ms=300,
            session_timeout_ms=15000,
            max_poll_interval_ms=300000,
        )

        self.queue = asyncio.Queue()
        self.llm = LLMClient()
        self.ing_service = DishIngredientsService()
        self.running = True

    async def start(self):
        await self.consumer.start()
        logger.info("✔ DishConsumer connected to Kafka")

        # Background worker for processing batches
        asyncio.create_task(self.worker_loop())
        logger.info("🚀 Ingredient Worker started")

        # Non-blocking message ingestion
        async for msg in self.consumer:
            await self.queue.put(json.loads(msg.value))
            logger.debug("📥 Queued dish for processing")

    async def worker_loop(self):
        """Independent worker that processes dishes in batches."""
        while self.running:
            batch = []

            try:
                # Grab up to 10 dishes or wait for 1 second
                while len(batch) < settings.LLM_BATCH_SIZE:
                    dish = await asyncio.wait_for(self.queue.get(), timeout=1)
                    batch.append(dish)
            except asyncio.TimeoutError:
                pass

            if not batch:
                continue

            await process_dish_batch(batch)


async def process_dish_batch(batch):
    """LLM, DB save, allergen publish, retry handling."""
    logger.info(f"🧠 Processing batch of {len(batch)} dishes")

    llm = LLMClient()
    service = DishIngredientsService()

    # ---------- LLM CALL ----------
    try:
        llm_results = await llm.extract_multiple(batch)
    except Exception:
        logger.exception("❌ LLM batch failure — sending all to retry topic")
        for dish in batch:
            await retry_producer.publish_retry(dish)
        return

    # ---------- PROCESS PER DISH ----------
    async with AsyncSessionLocal() as db:
        for result in llm_results:
            dish_id = result.get("dish_id")

            # LLM failed for this dish
            if not result.get("ingredients"):
                logger.warning(f"⚠️ LLM failed dish={dish_id} → sending to retry topic")
                await retry_producer.publish_retry({"dish_id": dish_id, "payload": result})
                continue

            # SUCCESS
            ingredients = result["ingredients"]

            # Save to DB
            try:
                await service.store_ingredients(
                    dish_id=dish_id,
                    ingredients=ingredients,
                    db=db
                )
                logger.info(f"💾 Saved ingredients for dish={dish_id}")
            except Exception:
                logger.exception(f"❌ Failed saving ingredients dish={dish_id}")
                continue

            # Publish to allergen pipeline
            await allergen_producer.publish_ingredients_ready(
                dish_id=dish_id,
                ingredients=ingredients
            )
            logger.info(f"📤 Sent allergen-ready event for dish={dish_id}")

    logger.info("✅ Batch completed")
