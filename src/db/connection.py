from sqlalchemy.ext.asyncio import create_async_engine
from src.common.config import settings

engine = create_async_engine(settings.DATABASE_URL, future=True, echo=False)
