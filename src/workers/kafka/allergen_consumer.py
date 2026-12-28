from src.workers.kafka.security import kafka_options
import json
import asyncio
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

from src.common.logger import get_logger
from src.common.config import settings
from src.db.session import AsyncSessionLocal

from src.allergen.allergen_service import AllergenService

logger = get_logger(__name__)


class AllergenSummaryConsumer:
    """
    Consumes dish ingredients from LLM extractor
    → Computes allergen summary
    → Saves to DB
    → Publishes dish-allergen-updated event
    """

    def __init__(self):
        self.consumer = AIOKafkaConsumer(
            settings.KAFKA_DISH_ING_READY,     
            **kafka_options(),
            group_id="allergen-summary-worker",
            enable_auto_commit=True
        )

        self.producer = AIOKafkaProducer(
            **kafka_options()
        )

        self.service = AllergenService()
        self.running = True

    async def start(self):
        for i in range(10):
            try:
                await self.consumer.start()
                await self.producer.start()
                logger.info("🌿 AllergenSummaryConsumer connected to Kafka")
                break
            except Exception as e:
                logger.warning("Kafka not ready (%s). Retrying...", e)
                await asyncio.sleep(2)
        else:
            logger.error("❌ AllergenSummaryConsumer could not connect to Kafka")
            return

        logger.info("📡 AllergenSummaryConsumer listening for events…")

        async for msg in self.consumer:
            try:
                payload = json.loads(msg.value.decode("utf-8"))
                dish_id = payload["dish_id"]
                ingredients = payload["ingredients"]

                logger.info(f"🧪 Computing allergen summary for dish {dish_id}")

                # Generate summary
                await self.service.compute_and_store(dish_id, ingredients)

                logger.info(f"🌱 Allergen summary saved for dish {dish_id}")


                logger.info(f"📤 Published allergen-updated event for dish {dish_id}")

            except Exception:
                logger.exception("❌ Error processing allergen summary event")

    async def stop(self):
        self.running = False
        try:
            await self.consumer.stop()
            await self.producer.stop()
            logger.info("🛑 AllergenSummaryConsumer stopped")
        except Exception:
            logger.exception("Error stopping AllergenSummaryConsumer")
