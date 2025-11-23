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

@restaurant_router.post("/", summary="Create a restaurant", response_model=RestaurantOut)
async def create_restaurant(payload: RestaurantCreate, db: AsyncSession = Depends(get_db)):
    try:
        r = await service.create_restaurant(payload, db)
        return r
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@restaurant_router.get("/", summary="List restaurants", response_model=list[RestaurantOut])
async def list_restaurants(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0), db: AsyncSession = Depends(get_db)):
    return await service.list_restaurants(db, limit=limit, offset=offset)

@restaurant_router.get("/{restaurant_id}", summary="Get restaurant by ID", response_model=RestaurantOut)
async def get_restaurant(restaurant_id: int, db: AsyncSession = Depends(get_db)):
    r = await service.get_restaurant(restaurant_id, db)
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return r
