from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Float, String, Integer, Boolean, DateTime, func
from src.db.base import Base

class Restaurant(Base):
    __tablename__ = "restaurants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True, unique=True)
    address: Mapped[str | None] = mapped_column(String(512), nullable=True)
    city: Mapped[str | None] = mapped_column(String(128), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    rating: Mapped[float | None] = mapped_column(Float,nullable=True)
    delivery_time : Mapped[str | None] = mapped_column(String(50), nullable=True) 
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
