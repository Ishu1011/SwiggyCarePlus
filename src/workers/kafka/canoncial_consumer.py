from src.workers.kafka.security import kafka_options
import asyncio
import json
from aiokafka import AIOKafkaConsumer

from src.db.session import AsyncSessionLocal
from src.dish_ingredients.dish_ingredients_service import DishIngredientsService
from src.common.logger import get_logger
from src.common.config import settings

from src.canonical.canonical_service import CanonicalService
from src.canonical.llm.normalization_client import NormalizationLLM
from src.workers.kafka.producer import global_producer
from src.workers.kafka.allergen_producer import allergen_producer

logger = get_logger(__name__)


class CanonicalNormalizeConsumer:

    def __init__(self):
        self.consumer = AIOKafkaConsumer(
            settings.KAFKA_CANONICAL_NORMALIZE,
            group_id="canonical-normalize-worker",
            **kafka_options(),
            enable_auto_commit=True,
        )

        self.producer = global_producer

        self.service = CanonicalService()
        self.llm = NormalizationLLM()

        self.batch = []
        self.BATCH_SIZE = settings.NORMALIZE_BATCH_SIZE
        self.FLUSH_TIME = settings.NORMALIZE_BATCH_WAIT
        self.ingredient_service = DishIngredientsService()

    async def start(self):
        logger.info("Starting CanonicalNormalizeConsumer...")
        await self.consumer.start()
        await self.producer.start()

        asyncio.create_task(self._periodic_flush())

        async for msg in self.consumer:
            print(">>>>>>>>>>>>>>>Received message for normalization:", msg.value)
            payload = json.loads(msg.value.decode())
            self.batch.append(payload)

            if len(self.batch) >= self.BATCH_SIZE:
                await self._flush_batch()

    async def _periodic_flush(self):
        while True:
            await asyncio.sleep(self.FLUSH_TIME)
            if self.batch:
                await self._flush_batch()

    async def _flush_batch(self):
        batch = self.batch[:]
        self.batch.clear()

        if not batch:
            return

        raw_names = [item["raw_name"] for item in batch]
        try:
            # Known raw names already have a canonical mapping; do not call the model again.
            unique_names = list(dict.fromkeys(raw_names))
            normalized_by_name = {}
            async with AsyncSessionLocal() as lookup_db:
                for name in unique_names:
                    raw_hash = await self.service.compute_raw_hash(name)
                    if await self.service.repo.get_mapping_by_raw_hash(lookup_db, raw_hash):
                        normalized_by_name[name] = name
            missing_names = [name for name in unique_names if name not in normalized_by_name]
            if missing_names:
                normalized = await self.llm.normalize_batch(missing_names)
                normalized_by_name.update(zip(missing_names, normalized))
            normalized_list = [normalized_by_name[name] for name in raw_names]
        except Exception:
            logger.error("Normalization failed for %s dishes; results remain unprocessed", len(batch))
            return

        async with AsyncSessionLocal() as db:
            for item, normalized in zip(batch, normalized_list):
                dish_id = item["dish_id"]
                raw_name = item["raw_name"]

                # process_dish now uses same db session
                result = await self.service.process_dish(
                    db=db,
                    dish_id=dish_id,
                    raw_name=raw_name,
                    normalized_name=normalized,
                )

                status = result["status"]
                canonical_id = result["canonical_id"]
                dish_id_for_reuse = result["dish_id_for_reuse"]

                # ============================
                #   REUSE INGREDIENTS PATH
                # ============================
                if status in ("raw-hit", "canonical-hit"):
                    ingredients = await self.ingredient_service.get_ingredients_for_dish(
                        dish_id_for_reuse, db
                    )

                    if ingredients:
                        await self.ingredient_service.store_ingredients(
                            dish_id=dish_id,
                            ingredients=ingredients,
                            db=db,
                        )

                        await allergen_producer.publish_ingredients_ready(
                            dish_id=dish_id,
                            ingredients=ingredients,
                        )

                        logger.info(
                            f"♻ Ingredients reused via {status} → dish={dish_id}, from dish={dish_id_for_reuse}"
                        )
                        continue

                    logger.warning(
                        f"⚠ {status} found canonical / raw match, but no ingredients available — sending to LLM"
                    )

                # ============================
                #   NEW OR NO INGREDIENTS → SEND TO LLM
                # ============================
                await self.producer.send(
                    settings.KAFKA_DISH_TOPIC,
                    {
                        "dish_id": dish_id,
                        "dish_name": normalized,
                        "canonical_id": canonical_id,
                        "canonical_name": normalized,
                    },
                )

                logger.info(
                    f"➡ Sent dish {dish_id} (canonical={canonical_id}) to LLM ingredient pipeline"
                )

    async def stop(self):
        await self.consumer.stop()
        await self.producer.stop()
