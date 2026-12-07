from datetime import datetime
from enum import Enum

from database import Base
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from user import User

from app.models.metric import WorkoutMetric


class SportType(Enum):
    swim = 1
    bike = 2
    rum = 3
    workout = 4
    other = 5


class Workout(Base):
    __tablename__ = "workout"
    __table_args__= (
        CheckConstraint("rpe >= 1 AND rpw <= 10", name="check_rpe_range")
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer,  ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    sport: Mapped[SportType] = mapped_column(SAEnum(SportType, name="sport_type_enum"), nullable=False)
    workout_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duration_sec: Mapped[int] = mapped_column(Integer, nullable=False)
    distance_m: Mapped[float] = mapped_column(Float, nullable=False)
    elevation_gain_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    s3_file_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
    rpe: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    user: Mapped["User"] = relationship(back_populates="workouts")
    metrics: Mapped["WorkoutMetric | None"] = relationship(back_populates="workout", cascade="all, delete-orphan")

