import json
from src.chatbot.chatbot_repository import ChatbotRepository
from src.chatbot.model.dto import ChatbotRequestDTO, ChatbotLLMResponseDTO, ChatbotFinalResponseDTO, DishDTO
from src.common.logger import get_logger
from src.common.config import settings
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from sqlalchemy.ext.asyncio import AsyncSession
from src.common.constants import CONSTANTS

logger = get_logger(__name__)

class ChatbotService:

    def __init__(self):
        self.model = ChatNVIDIA(
            model=settings.LLM_MODEL_NAME,
            base_url=settings.LLM_BASE_URL,
            api_key=settings.LLM_API_KEY,
        )
        self.repo = ChatbotRepository()

    async def handle_query(self, dto: ChatbotRequestDTO, db: AsyncSession):

        user_prompt = f"""
            User query:
            {dto.message}
        """

        full_prompt =  CONSTANTS.SYSTEM_PROMPT+ "\n" + user_prompt

        logger.info("Calling LLM for NL → SQL")

        raw = ""
        try:
            response = await self.model.ainvoke(full_prompt)

            raw = response.content if hasattr(response, "content") else None

            logger.error("DEBUG LLM raw: %s", raw)

            if not raw or raw.strip() == "":
                raise ValueError("LLM returned empty response")
            
            safe_raw = raw.replace("\n", " ").replace("\r", " ")
            data = json.loads(safe_raw)
            
            llm_dto = ChatbotLLMResponseDTO(**data)
            if(llm_dto.answer is None or llm_dto.answer.strip() == ""):
                return ChatbotFinalResponseDTO(
                    reply=llm_dto.reply,
                    dishes=[],
                    greeting=True
                )

        except Exception as e:
            logger.error("Failed to parse LLM output.\nRaw:\n%s", raw)
            raise

        # Execute SQL
        dishes_raw = await self.repo.execute_sql(llm_dto.answer,db)

        dishes_list = [DishDTO(**row) for row in dishes_raw]

        # Build final response
        return ChatbotFinalResponseDTO(
            reply=llm_dto.reply,
            dishes=dishes_list
        )