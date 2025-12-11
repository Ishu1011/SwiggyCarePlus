from typing import List, Optional
from pydantic import BaseModel

from src.dish.model.dto import DishOut

class ChatbotRequestDTO(BaseModel):
    message: str

class ChatbotLLMResponseDTO(BaseModel):
    reply: str
    answer: str     
    
class DishDTO(BaseModel):
    id: int
    name: str
    description: str | None
    rating: float | None
    price: float
    image_url: str | None
    restaurant_id: int

class ChatbotFinalResponseDTO(BaseModel):
    reply: str
    dishes: List[DishDTO]
    greeting: bool = False
