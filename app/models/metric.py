from sqlalchemy import Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.workout import Workout


class WorkoutMetric(Base):
    __tablename__ = "workout_metrics"

    workout_id: Mapped[int] = mapped_column(Integer, ForeignKey(column="workout.id", ondelete="CASCADE"), primary_key=True, autoincrement=True)
    avg_power: Mapped[float | None] = mapped_column(Float, nullable=True)
    normalized_power: Mapped[float | None] = mapped_column(Float, nullable=True)
    avg_hr: Mapped[float | None] = mapped_column(Integer, nullable=True)
    max_hr: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cardiac_drift: Mapped[float | None] = mapped_column(Float, nullable=True)
    training_load: Mapped[float | None] = mapped_column(Float, nullable=True)

    workout: Mapped["Workout"] = relationship(back_populates="metrics")

    def __repr__(self) -> str:
        return (
            f"<WorkoutMetric workout_id={self.workout_id} "
            f"avg_power={self.avg_power} avg_hr={self.avg_hr}>"
        )