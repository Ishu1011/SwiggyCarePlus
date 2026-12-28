from src.authentication.admin import require_admin
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.session import AsyncSessionLocal
from src.restaurant.model.dto import RestaurantCreate, RestaurantOut
from src.restaurant.restaurant_service import RestaurantService

restaurant_router = APIRouter()
service = RestaurantService()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

@restaurant_router.post("/", summary="Create multiple restaurant", dependencies=[Depends(require_admin)])
async def create_multiple_restaurants(restaurants: list[RestaurantCreate],db: AsyncSession = Depends(get_db)):
    return await service.create_many_restaurants(db, restaurants)


@restaurant_router.get("/", summary="List restaurants", response_model=list[RestaurantOut])
async def list_restaurants(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0), db: AsyncSession = Depends(get_db)):
    return await service.list_restaurants(db, limit=limit, offset=offset)

@restaurant_router.get("/{restaurant_id}", summary="Get restaurant by ID", response_model=RestaurantOut)
async def get_restaurant(restaurant_id: int, db: AsyncSession = Depends(get_db)):
    r = await service.get_restaurant(restaurant_id, db)
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return r
