from datetime import datetime
from typing import Dict, Any

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB

from src.db.base import Base


class AllergenSummary(Base):
    __tablename__ = "allergen_summary"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # One-to-one relation with Dish
    dish_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("dishes.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )

    # summary stored as JSONB
    summary: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # relationship back to Dish
    dish = relationship("Dish", back_populates="allergen_summary")
