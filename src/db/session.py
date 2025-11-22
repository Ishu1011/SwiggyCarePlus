from sqlalchemy.ext.asyncio import async_sessionmaker
from src.db.connection import engine

AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)
