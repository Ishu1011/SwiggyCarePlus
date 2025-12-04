# canonical/canonical_producer.py
from src.workers.kafka.producer import global_producer
from src.common.config import settings

class CanonicalProducer:
    async def publish(self, dish_id: int, raw_name: str):
        await global_producer.send(
            settings.KAFKA_CANONICAL_NORMALIZE,
            {"dish_id": dish_id, "raw_name": raw_name}
        )

canonical_producer = CanonicalProducer()
