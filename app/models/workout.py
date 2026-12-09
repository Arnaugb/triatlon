from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum as SAEnum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.metric import WorkoutMetric
    from app.models.user import User


class SportType(str, Enum):
    swim = "swim"
    bike = "bike"
    run = "run"
    workout = "workout"
    other = "other"


class Workout(Base):
    __tablename__ = "workouts"
    __table_args__ = (
        CheckConstraint("rpe >= 1 AND rpe <= 10", name="check_rpe_range"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sport: Mapped[SportType] = mapped_column(
        SAEnum(SportType, name="sport_type_enum"), nullable=False
    )
    workout_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duration_sec: Mapped[int] = mapped_column(Integer, nullable=False)
    distance_m: Mapped[float] = mapped_column(Float, nullable=False)
    elevation_gain_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    s3_file_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
    rpe: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    user: Mapped[User] = relationship("User", back_populates="workouts")
    metrics: Mapped[WorkoutMetric | None] = relationship(
        "WorkoutMetric", back_populates="workout", cascade="all, delete-orphan", uselist=False
    )

    def __repr__(self) -> str:
        return f"<Workout id={self.id} sport={self.sport.value} date={self.workout_date}>"