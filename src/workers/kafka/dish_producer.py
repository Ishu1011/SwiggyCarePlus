from src.workers.kafka.producer import global_producer
from src.common.config import settings

class DishProducer:
    async def publish(self, dish):
        await global_producer.send(
            settings.KAFKA_DISH_TOPIC,
            dish
        )

producer = DishProducer()
