from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy import (
    Enum as SAEnum,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.interval import WorkoutInterval
    from app.models.user import User


class SportType(str, Enum):
    swim = "swim"
    bike = "bike"
    run = "run"
    strength = "strength"


class WorkoutType(str, Enum):
    easy = "easy"
    tempo = "tempo"
    intervals = "intervals"
    long = "long"
    race = "race"
    strength = "strength"
    other = "other"


class WorkoutStatus(str, Enum):
    planned = "planned"
    completed = "completed"
    skipped = "skipped"
    modified = "modified"


class Workout(Base):
    __tablename__ = "workouts"
    __table_args__ = (
        CheckConstraint("rpe >= 1 AND rpe <= 10", name="check_rpe_range"),
        CheckConstraint("fatigue_score >= 1 AND fatigue_score <= 10", name="check_fatigue_range"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Planificación
    week_start_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    scheduled_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    sport: Mapped[SportType] = mapped_column(
        SAEnum(SportType, name="sport_type_enum"), nullable=False
    )
    workout_type: Mapped[WorkoutType] = mapped_column(
        SAEnum(WorkoutType, name="workout_type_enum"), nullable=False
    )
    planned_title: Mapped[str] = mapped_column(String(250), nullable=False)
    planned_description: Mapped[str] = mapped_column(Text, nullable=False)
    planned_duration_min: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Estado y feedback real
    status: Mapped[WorkoutStatus] = mapped_column(SAEnum(WorkoutStatus, name="workout_status_enum"),nullable=False,default=WorkoutStatus.planned,)
    actual_duration_sec: Mapped[int | None] = mapped_column(Integer, nullable=True)
    actual_distance_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    elevation_gain_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    avg_hr: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rpe: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fatigue_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relaciones
    user: Mapped[User] = relationship("User", back_populates="workouts")
    intervals: Mapped[list[WorkoutInterval]] = relationship(
        "WorkoutInterval", back_populates="workout", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Workout id={self.id} date={self.scheduled_date} sport={self.sport.value} status={self.status.value}>"