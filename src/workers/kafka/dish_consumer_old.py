from src.workers.kafka.security import kafka_options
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

class DishConsumer:
    def __init__(self):
        self.consumer = AIOKafkaConsumer(
            settings.KAFKA_DISH_TOPIC,
            **kafka_options(),
            group_id="dish-ingredient-extractor",
            enable_auto_commit=True,
        )

        self.batcher = DishBatcher()
        self.llm = LLMClient()
        self.ing_service = DishIngredientsService()
        self.running = True

    async def safe_process_batch(self, dishes):
        """Never let LLM failures kill the consumer."""
        try:
            await self.process_batch(dishes)
        except Exception as e:
            logger.exception("❌ LLM batch failed but consumer continues")

    async def process_batch(self, dishes):
        logger.info("Processing batch of %d dishes via LLM", len(dishes))

        async with AsyncSessionLocal() as db:
            results = await self.llm.extract_multiple(dishes)

            for result in results:
                try:
                    dish_id = result["dish_id"]
                    ingredients = result["ingredients"]

                    # 1️⃣ Save to DB
                    try:
                        await self.ing_service.store_ingredients(
                            dish_id=dish_id,
                            ingredients=ingredients,
                            db=db
                        )
                    except:
                        logger.exception(f"Failed saving ingredients for dish {dish_id}")
                    
                    event = {
                        "dish_id": dish_id,
                        "ingredients": ingredients
                    }

                    await allergen_producer.publish_ingredients_ready(
                        dish_id=dish_id,
                        ingredients=ingredients
                    )

                except:
                    logger.exception("Failed saving ingredients")
                

        logger.info("Batch saved successfully")

    async def start(self):
        # Robust retry
        for attempt in range(15):
            try:
                await self.consumer.start()
                logger.info("Kafka consumer connected ✔")
                break
            except Exception as e:
                logger.warning("Kafka not ready (%s). Retrying...", e)
                await asyncio.sleep(2)
        else:
            logger.error("Could not connect to Kafka")
            return

        # Start periodic flush
        asyncio.create_task(self._periodic_flush())

        logger.info("Consumer loop running...")

        while self.running:
            try:
                async for msg in self.consumer:
                    dish = json.loads(msg.value.decode())
                    batch = await self.batcher.add(dish)
                    if batch:
                        asyncio.create_task(self.safe_process_batch(batch))

            except Exception:
                logger.exception("Consumer crashed — restarting in 2s")
                await asyncio.sleep(2)

        logger.info("Exiting consumer loop")

    async def _periodic_flush(self):
        while self.running:
            await asyncio.sleep(self.batcher.flush_interval)
            batch = await self.batcher.flush()
            if batch:
                asyncio.create_task(self.safe_process_batch(batch))

    async def stop(self):
        self.running = False
        try:
            await self.consumer.stop()
        except:
            pass
