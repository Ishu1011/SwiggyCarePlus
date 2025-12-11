from fastapi import APIRouter
from fastapi.params import Depends
from src.chatbot.chatbot_service import ChatbotService
from src.chatbot.model.dto import ChatbotRequestDTO, ChatbotFinalResponseDTO
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.session import AsyncSessionLocal

chat_router = APIRouter()
service = ChatbotService()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

@chat_router.post("/query", response_model=ChatbotFinalResponseDTO)
async def query_chatbot(body: ChatbotRequestDTO, db: AsyncSession = Depends(get_db)):
    return await service.handle_query(body, db)
