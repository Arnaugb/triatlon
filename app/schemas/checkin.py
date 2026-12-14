import uuid
from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class CheckinCreate(BaseModel):
    date: date
    resting_hr: int | None = Field(default=None, ge=30, le=150)
    sleep_quality: int = Field(ge=1, le=5)
    muscle_soreness: int = Field(ge=1, le=5)


class CheckinOut(CheckinCreate):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID