# canonical/canonical_consumer.py

import asyncio
import json
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

from src.common.logger import get_logger
from src.common.config import settings

from src.canonical.canonical_utils import clean_name, sha1_hash
from src.canonical.canonical_service import CanonicalService
from src.canonical.llm.normalization_client import NormalizationLLM
from src.workers.kafka.producer import global_producer

logger = get_logger(__name__)


class CanonicalNormalizeConsumer:

    def __init__(self):
        self.consumer = AIOKafkaConsumer(
            settings.KAFKA_CANONICAL_NORMALIZE,
            group_id="canonical-normalize-worker",
            bootstrap_servers=settings.KAFKA_BROKER,
            enable_auto_commit=True
        )

        self.producer = global_producer

        self.service = CanonicalService()
        self.llm = NormalizationLLM()

        self.batch = []
        self.BATCH_SIZE = settings.NORMALIZE_BATCH_SIZE
        self.FLUSH_TIME = settings.NORMALIZE_BATCH_WAIT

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

    # async def _flush_batch(self):
    #     batch = self.batch[:]
    #     self.batch.clear()

    #     names = [item["raw_name"] for item in batch]
    #     normalized_list = await self.llm.normalize_batch(names)

    #     for item, normalized in zip(batch, normalized_list):
    #         dish_id = item["dish_id"]
    #         raw_name = item["raw_name"]

    #         cleaned = clean_name(raw_name)
    #         raw_hash = sha1_hash(cleaned)

    #         canonical_id, is_new = await self.service.canonicalize_and_store(
    #             dish_id=dish_id,
    #             normalized_name=normalized,
    #             raw_hash=raw_hash,
    #         )

    #         if is_new:
    #             # send new canonical dish to INGREDIENT pipeline
    #             await self.producer.send(
    #                 settings.KAFKA_DISH_TOPIC,
    #                 {
    #                     "canonical_id": canonical_id,
    #                     "canonical_name": normalized
    #                 }
    #             )
    #             logger.info(f"🆕 New canonical dish {canonical_id} → sent for ingredient extraction")

    #         else:
    #             logger.info(f"♻ Reused canonical dish {canonical_id}")

    async def _flush_batch(self):
        batch = self.batch[:]
        self.batch.clear()

        names = [item["raw_name"] for item in batch]
        normalized_list = await self.llm.normalize_batch(names)

        for item, normalized in zip(batch, normalized_list):
            dish_id = item["dish_id"]

            cleaned = clean_name(normalized)
            raw_hash = sha1_hash(cleaned)

            canonical_id, is_new = await self.service.canonicalize_and_store(
                dish_id=dish_id,
                normalized_name=normalized,
                raw_hash=raw_hash,
            )

            # Publish with full info
            await self.producer.send(
                settings.KAFKA_DISH_TOPIC,
                {
                    "dish_id": dish_id,
                    "dish_name": normalized,
                    "canonical_id": canonical_id,
                    "canonical_name": normalized,
                }
            )

            logger.info(f"Sent dish_id={dish_id}, canonical={canonical_id} → ingredient pipeline")

    async def stop(self):
        await self.consumer.stop()
        await self.producer.stop()
