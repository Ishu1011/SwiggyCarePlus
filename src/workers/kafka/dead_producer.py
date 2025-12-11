import json
from src.workers.kafka.producer import global_producer
from src.common.config import settings


class DeadProducer:
    async def publish_dead(self, dish):
        await global_producer.send(
            settings.KAFKA_DISH_DEAD_TOPIC,
            dish
        )

dead_producer = DeadProducer()
