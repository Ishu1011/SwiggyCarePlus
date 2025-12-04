# canonical/model/dto.py
from pydantic import BaseModel

class CanonicalNormalizeInput(BaseModel):
    dish_id: int
    raw_name: str

class CanonicalNormalizeResult(BaseModel):
    dish_id: int
    normalized_name: str
    raw_hash: str
