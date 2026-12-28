from src.workers.kafka.security import kafka_options
import json
from aiokafka import AIOKafkaProducer
from src.common.logger import get_logger
from src.common.config import settings

logger = get_logger(__name__)

class GlobalProducer:
    def __init__(self):
        self.producer = None
        self.started = False

    async def start(self):
        if self.started:
            return
        self.producer = AIOKafkaProducer(
            **kafka_options()
        )
        await self.producer.start()
        self.started = True
        logger.info("🌐 Global Kafka Producer started")

    async def stop(self):
        if self.producer:
            await self.producer.stop()
            logger.info("🌐 Global Kafka Producer stopped")

    async def send(self, topic: str, payload: dict):
        if not self.started:
            await self.start()
        await self.producer.send_and_wait(
            topic,
            json.dumps(payload).encode("utf-8")
        )

global_producer = GlobalProducer()
