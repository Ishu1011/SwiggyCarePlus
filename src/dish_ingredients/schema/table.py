from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from src.db.base import Base

class DishIngredient(Base):
    __tablename__ = "dish_ingredients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    dish_id: Mapped[int] = mapped_column(Integer, ForeignKey("dishes.id"), unique=True, index=True)
    ingredients: Mapped[dict] = mapped_column(JSONB, nullable=False)
    
    dish = relationship("Dish", back_populates="ingredients_rel")