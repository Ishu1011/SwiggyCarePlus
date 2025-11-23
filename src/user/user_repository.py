from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.user.schema.table import User

class UserRepository:
    async def create(self, db: AsyncSession, email: str, hashed_password: str, full_name: str | None):
        user = User(
            email=email,
            hashed_password=hashed_password,
            full_name=full_name
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    async def get_by_email(self, db: AsyncSession, email: str):
        query = select(User).where(User.email == email)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_id(self, db: AsyncSession, user_id: int):
        query = select(User).where(User.id == user_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()
