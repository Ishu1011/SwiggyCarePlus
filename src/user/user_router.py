from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.user.user_service import UserService
from src.user.model.dto import UserCreate, UserLogin, UserAllergyUpdate
from src.authentication.auth import get_current_user, get_db


user_router = APIRouter()
service = UserService()

@user_router.post("/signup")
async def signup(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    try:
        user_request, token = await service.signup(db, payload)
        return {"id": user_request.id, "email": user_request.email, "token": token}
    except ValueError as e:
        raise HTTPException(400, str(e))


@user_router.post("/login")
async def login(payload: UserLogin, db: AsyncSession = Depends(get_db)):
    try:
        u, token = await service.login(db, payload)
        return {"id": u.id, "email": u.email, "token": token}
    except ValueError as e:
        raise HTTPException(401, str(e))


@user_router.post("/allergies", openapi_extra={"security": [{"BearerAuth": []}]})
async def set_allergies(
    payload: UserAllergyUpdate,
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await service.update_allergies(db, user.id, payload)
    return {"status": "updated"}


@user_router.get("/allergies", openapi_extra={"security": [{"BearerAuth": []}]})
async def get_allergies(
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return {"allergies": await service.get_allergies(db, user.id)}