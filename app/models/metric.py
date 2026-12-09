from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.workout import Workout


class WorkoutMetric(Base):
    __tablename__ = "workout_metrics"

    workout_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("workouts.id", ondelete="CASCADE"),
        primary_key=True,
        autoincrement=False,
    )
    avg_power: Mapped[float | None] = mapped_column(Float, nullable=True)
    normalized_power: Mapped[float | None] = mapped_column(Float, nullable=True)
    avg_hr: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_hr: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cardiac_drift_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    training_load: Mapped[float | None] = mapped_column(Float, nullable=True)

    workout: Mapped[Workout] = relationship("Workout", back_populates="metrics")

    def __repr__(self) -> str:
        return (
            f"<WorkoutMetric workout_id={self.workout_id} "
            f"avg_power={self.avg_power} avg_hr={self.avg_hr}>"
        )