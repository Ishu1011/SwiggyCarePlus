from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.authentication.jwt import verify_access_token
from src.user.user_repository import UserRepository
from src.db.session import AsyncSessionLocal


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/user/login")
user_repository = UserRepository()


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
):
    data = verify_access_token(token)
    if not data or "sub" not in data:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = await user_repository.get_by_id(db, int(data["sub"]))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user
