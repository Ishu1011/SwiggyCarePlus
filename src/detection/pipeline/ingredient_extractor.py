from src.common.logger import get_logger
from src.detection.pipeline.llm_client import LLMClient

logger = get_logger(__name__)

class IngredientExtractor:
    def __init__(self):
        self.llm = LLMClient()

    async def extract(self, text: str):
        logger.info("LLM: Extracting possible ingredients")
        return await self.llm.extract_ingredients(text)
