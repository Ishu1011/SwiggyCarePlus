from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from src.user.schema.table import User, UserAllergy


class UserRepository:
    async def get_by_email(self, db: AsyncSession, email: str):
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, email: str, password_hash: str):
        u = User(email=email, password_hash=password_hash)
        db.add(u)
        await db.commit()
        await db.refresh(u)
        return u

    async def get_by_id(self, db: AsyncSession, user_id: int):
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def set_allergies(self, db: AsyncSession, user_id: int, items: list[str]):
        await db.execute(delete(UserAllergy).where(UserAllergy.user_id == user_id))
        rows = [UserAllergy(user_id=user_id, allergen=a) for a in items]
        db.add_all(rows)
        await db.commit()

    async def list_allergies(self, db: AsyncSession, user_id: int):
        result = await db.execute(select(UserAllergy).where(UserAllergy.user_id == user_id))
        return list(result.scalars())
