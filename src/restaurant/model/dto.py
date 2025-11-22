from pydantic import BaseModel, Field

class RestaurantCreate(BaseModel):
    name: str = Field(..., description="Official restaurant name")
    address: str | None = Field(None, description="Human-readable address")
    city: str | None = Field(None, description="City")
    phone: str | None = Field(None, description="Contact phone number")

class RestaurantOut(BaseModel):
    id: int
    name: str
    address: str | None
    city: str | None
    phone: str | None
    is_active: bool

    class Config:
        from_attributes = True
