from pydantic import BaseModel
from typing import List

class IngredientScore(BaseModel):
    ingredient: str
    probability: float

class DishIngredientCreate(BaseModel):
    dish_id: int
    ingredients: List[IngredientScore]

class DishIngredientOut(BaseModel):
    id: int
    dish_id: int
    ingredients: List[IngredientScore]

    class Config:
        from_attributes = True
