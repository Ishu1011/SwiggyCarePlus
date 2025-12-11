from typing import Dict, List, Optional
from pydantic import BaseModel, Field

from src.allergen.schema.table import AllergenSummary

class DishCreate(BaseModel):
    restaurant_id: int = Field(..., description="ID of the linked restaurant")
    name: str = Field(..., description="Dish name")
    description: str | None = Field(None, description="Short description")
    image_url: str | None = Field(None, description="Dish Image URL")
    rating: float | None = Field(None, description="Average rating of the dish")
    price: float = Field(..., description="Price of the dish")

class DishOut(BaseModel):
    id: int
    restaurant_id: int
    name: str
    description: str | None
    rating: float | None
    price: float
    image_url: str | None
    is_active: bool

    allergen_summary: Optional[Dict[str, float]] = None

class DishWithIngredientsOut(DishOut):
    ingredients: List[Dict] | None = None
