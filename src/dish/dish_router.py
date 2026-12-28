from src.authentication.admin import require_admin
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.session import AsyncSessionLocal
from src.dish.model.dto import DishCreate, DishOut, DishWithIngredientsOut
from src.dish.dish_service import DishService

dish_router = APIRouter()
service = DishService()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

@dish_router.post("/multiple", dependencies=[Depends(require_admin)])
async def create_multiple_dishes(dishes: list[DishCreate], db: AsyncSession = Depends(get_db)):
    return await service.create_multiple_dishes(db, dishes)

@dish_router.get("/", summary="List all dishes", response_model=list[DishOut])
async def list_dishes(limit: int = Query(50, ge=1), offset: int = Query(0, ge=0), is_veg: Optional[bool] = Query(None), db: AsyncSession = Depends(get_db)):
    return await service.list_dishes(db, limit=limit, offset=offset, is_veg=is_veg)

@dish_router.get("/{dish_id}", summary="Get dish by ID", response_model=DishWithIngredientsOut)
async def get_dish(dish_id: int, db: AsyncSession = Depends(get_db)):
    d = await service.get_dish(dish_id, db)
    if not d:
        raise HTTPException(status_code=404, detail="Dish not found")
    return d

@dish_router.get("/restaurant/{restaurant_id}", summary="List dishes for restaurant", response_model=list[DishOut])
async def list_restaurant_dishes(restaurant_id: int, db: AsyncSession = Depends(get_db)):
    return await service.list_by_restaurant(restaurant_id, db)
