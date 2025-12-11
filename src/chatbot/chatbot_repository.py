from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from src.chatbot.model.dto import ChatbotLLMResponseDTO

class ChatbotRepository:

    async def execute_sql(self,sql: str,db: AsyncSession):
            result = await db.execute(text(sql))
            rows = result.mappings().all()
            return [dict(row) for row in rows]
