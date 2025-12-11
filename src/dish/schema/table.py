from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Float, String, Integer, Boolean, ForeignKey
from src.db.base import Base

class Dish(Base):
    __tablename__ = "dishes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    restaurant_id: Mapped[int] = mapped_column(Integer, ForeignKey("restaurants.id"), index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    rating: Mapped[float | None] = mapped_column(Float, nullable=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_veg: Mapped[bool] = mapped_column(Boolean, default=False)
    image_url: Mapped[str] = mapped_column(String, nullable=True) 
    allergen_summary = relationship(
        "AllergenSummary",
        uselist=False,
        back_populates="dish",
        lazy="selectin"
    )

    ingredients_rel = relationship(
        "DishIngredient",
        uselist=False,
        back_populates="dish",
        lazy="selectin"   
    )
