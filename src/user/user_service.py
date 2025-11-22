from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from src.common.logger import get_logger
from src.user.user_repository import UserRepository
from src.user.model.dto import UserCreate, UserLogin

logger = get_logger(__name__)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserService:
    def __init__(self):
        self.repo = UserRepository()

    def hash_password(self, password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(self, plain: str, hashed: str) -> bool:
        return pwd_context.verify(plain, hashed)

    async def register(self, payload: UserCreate, db: AsyncSession):
        logger.info("Processing user registration for %s", payload.email)

        existing = await self.repo.get_by_email(db, payload.email)
        if existing:
            raise ValueError("Email already registered")

        hashed_pw = self.hash_password(payload.password)
        return await self.repo.create(db, payload.email, hashed_pw, payload.full_name)

    async def login(self, payload: UserLogin, db: AsyncSession):
        logger.info("Processing user login for %s", payload.email)

        user = await self.repo.get_by_email(db, payload.email)
        if not user or not self.verify_password(payload.password, user.hashed_password):
            raise ValueError("Invalid email or password")

        return user
