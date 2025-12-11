from pydantic import BaseModel, Field

class RestaurantCreate(BaseModel):
    name: str = Field(..., description="Official restaurant name")
    address: str | None = Field(None, description="Human-readable address")
    city: str | None = Field(None, description="City")
    phone: str | None = Field(None, description="Contact phone number")
    image_url: str | None = Field(None, description="URL to the restaurant's image")
    rating: float | None = Field(None, description="Average rating of the restaurant")
    delivery_time: str | None = Field(None, description="Estimated delivery time")

class RestaurantOut(BaseModel):
    id: int
    name: str
    address: str | None
    city: str | None
    phone: str | None
    image_url: str | None
    rating: float | None
    delivery_time: str | None
    is_active: bool

    class Config:
        from_attributes = True
