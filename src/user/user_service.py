from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession

from src.user.user_repository import UserRepository
from src.user.model.dto import UserCreate, UserLogin, UserAllergyUpdate
from src.authentication.jwt import create_access_token


pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    def __init__(self):
        self.repo = UserRepository()

    async def signup(self, db: AsyncSession, payload: UserCreate):
        exists = await self.repo.get_by_email(db, payload.email)
        if exists:
            raise ValueError("Email already exists")

        hashed = pwd.hash(payload.password)
        u = await self.repo.create(db, payload.email, hashed)
        token = create_access_token({"sub": str(u.id)})
        return u, token

    async def login(self, db: AsyncSession, payload: UserLogin):
        u = await self.repo.get_by_email(db, payload.email)
        if not u or not pwd.verify(payload.password, u.password_hash):
            raise ValueError("Invalid credentials")

        token = create_access_token({"sub": str(u.id)})
        return u, token

    async def update_allergies(self, db: AsyncSession, user_id: int, payload: UserAllergyUpdate):
        await self.repo.set_allergies(db, user_id, payload.allergies)

    async def get_allergies(self, db: AsyncSession, user_id: int):
        rows = await self.repo.list_allergies(db, user_id)
        return [r.allergen for r in rows]
