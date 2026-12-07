from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.workout import Workout
from app.models.checkin import DailyCheckins


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255),unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str | None] = mapped_column(String(255), nullable=False)
    weight_kg: Mapped[float | None] = mapped_column(Float, nullable=False)    
    ftp_watts: Mapped[int | None] = mapped_column(Integer, nullable=False)
    threshold_pace_sec_km: Mapped[int | None] = mapped_column(Integer, nullable=False)
    max_hr: Mapped[int | None] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    workouts: Mapped[list["Workout"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    daily_checkins: Mapped[list["DailyCheckins"]] = relationship(back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"User: id={self.id}, name={self.full_name}, created_at={self.created_at}"