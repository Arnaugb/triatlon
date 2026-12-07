from datetime import datetime as date_type

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Integer,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.user import User


class DailyCheckins(Base):
    __tablename__= "daily_checkins"
    __table_args__= (
        CheckConstraint("sleep_quality >= 1 AND sleep_quality <= 5", name="check_sleep_quality"),
        CheckConstraint("muscle_soreness >= 1 AND muscle_soreness <= 5", name="check_muscle_soreness"),
        UniqueConstraint("user_id", "date", name="uq_user_date")
        )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    date: Mapped[date_type] = mapped_column(Date(timezone=True), server_default=func.current_date(), nullable=False)
    resting_hr: Mapped[int] = mapped_column(Integer, nullable=False)
    sleep_quality: Mapped[int] = mapped_column(Integer, nullable=False)
    muscle_soreness: Mapped[int] = mapped_column(Integer, nullable=False)

    user: Mapped["User"] = relationship(back_populates="daily_checkins")

    def __repr__(self):
        return f"<DailyCheckin user_id={self.user_id} date={self.date}>"