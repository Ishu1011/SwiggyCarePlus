from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.session import AsyncSessionLocal
from src.user.model.dto import UserCreate, UserLogin, UserOut
from src.user.user_service import UserService

user_router = APIRouter()
service = UserService()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

@user_router.post("/register", summary="Register a new user", response_model=UserOut)
async def register_user(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    try:
        user = await service.register(payload, db)
        return user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@user_router.post("/login", summary="Authenticate a user", response_model=UserOut)
async def login_user(payload: UserLogin, db: AsyncSession = Depends(get_db)):
    try:
        user = await service.login(payload, db)
        return user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@user_router.get("/{user_id}", summary="Get user by ID", response_model=UserOut)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await service.repo.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
