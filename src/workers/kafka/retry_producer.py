import json
from src.workers.kafka.producer import global_producer
from src.common.config import settings


class RetryProducer:
    async def publish_retry(self, dish):
        await global_producer.send(
            settings.KAFKA_DISH_RETRY_TOPIC,
            dish
        )

retry_producer = RetryProducer()
