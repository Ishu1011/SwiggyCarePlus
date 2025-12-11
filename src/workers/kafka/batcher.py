import asyncio
from typing import List
from src.common.config import settings
from src.common.logger import get_logger

logger = get_logger(__name__)

class DishBatcher:
    def __init__(self):
        self.items = []
        self.lock = asyncio.Lock()
        self.max_batch_size = settings.LLM_BATCH_SIZE
        self.flush_interval = settings.LLM_BATCH_WAIT

    async def add(self, dish):
        async with self.lock:
            self.items.append(dish)

            if len(self.items) >= self.max_batch_size:
                return await self.flush()
            return None

    async def flush(self):
        async with self.lock:
            if not self.items:
                return None
            batch = self.items[:]
            self.items.clear()
            return batch
        
    async def size(self):
        async with self.lock:
            return len(self.items)
