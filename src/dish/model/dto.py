from pydantic import BaseModel, Field

class DishCreate(BaseModel):
    restaurant_id: int = Field(..., description="ID of the linked restaurant")
    name: str = Field(..., description="Dish name")
    description: str | None = Field(None, description="Short description")
    ingredients: str | None = Field(None, description="List of ingredients text")

class DishOut(BaseModel):
    id: int
    restaurant_id: int
    name: str
    description: str | None
    ingredients: str | None
    is_active: bool

    class Config:
        from_attributes = True
