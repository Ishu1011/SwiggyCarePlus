from pydantic import BaseModel
from typing import List

class DishItem(BaseModel):
    dish_id: int
    dish_name: str
    description: str

class IngredientScore(BaseModel):
    ingredient: str
    probability: float

class DishExtractionResult(BaseModel):
    dish_id: int
    dish_name: str
    extracted_ingredients: List[IngredientScore]

class BatchDetectionRequest(BaseModel):
    dishes: List[DishItem]

class BatchDetectionResponse(BaseModel):
    results: List[DishExtractionResult]

class DishExtractionResult(BaseModel):
    dish_id: int
    dish_name: str
    extracted_ingredients: List[IngredientScore]
    raw_text: str | None = None

    class Config:
        from_attributes = True