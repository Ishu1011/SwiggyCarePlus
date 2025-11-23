import json
from aiokafka import AIOKafkaProducer
from src.common.config import settings
from src.common.logger import get_logger

logger = get_logger(__name__)


class DishProducer:
    """
    Singleton wrapper for AIOKafkaProducer
    - start() is idempotent
    - producer stays active entire app lifecycle
    - publish_dish() lazily starts producer if needed
    """

    def __init__(self):
        self._producer: AIOKafkaProducer | None = None
        self._started = False

    async def start(self):
        if self._started:
            return

        if self._producer is None:
            self._producer = AIOKafkaProducer(
                bootstrap_servers=settings.KAFKA_BROKER,
                linger_ms=5
            )

        await self._producer.start()
        self._started = True
        logger.info("DishProducer connected → %s", settings.KAFKA_BROKER)

    async def stop(self):
        if not self._producer:
            return
        try:
            await self._producer.stop()
            logger.info("DishProducer stopped")
        finally:
            self._producer = None
            self._started = False

    async def publish_dish(self, dish: dict):
        if not self._started:
            logger.warning("Producer not started; attempting lazy start...")
            await self.start()

        await self._producer.send_and_wait(
            settings.KAFKA_DISH_TOPIC,
            json.dumps(dish).encode("utf-8"),
        )
        logger.info("📨 Published dish to Kafka → %s", dish.get("dish_name"))


# Export global singleton instance
producer = DishProducer()
