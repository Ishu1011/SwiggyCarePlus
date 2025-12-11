# canonical/schema/table.py
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from src.db.base import Base

class CanonicalDish(Base):
    __tablename__ = "canonical_dishes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    canonical_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    canonical_name: Mapped[str] = mapped_column(String(255), nullable=False)
    canonical_slug: Mapped[str] = mapped_column(String(255), nullable=False)
    source_dish_id: Mapped[int] = mapped_column(ForeignKey("dishes.id"), index=True, nullable=True)

class DishCanonicalMap(Base):
    __tablename__ = "dish_canonical_map"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    dish_id: Mapped[int] = mapped_column(ForeignKey("dishes.id"), index=True)
    canonical_id: Mapped[int] = mapped_column(ForeignKey("canonical_dishes.id"), index=True)

    raw_hash: Mapped[str] = mapped_column(String(64), index=True)

    __table_args__ = (
        UniqueConstraint("raw_hash", name="uq_raw_hash"),
    )
