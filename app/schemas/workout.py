import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field

from app.models.workout import SportType, WorkoutStatus, WorkoutType
from app.services.metrics import (
    calc_bike_speed_kmh,
    calc_run_pace_sec_per_km,
    calc_swim_pace_sec_per_100m,
)


class IntervalCreate(BaseModel):
    label: str = Field(min_length=1, max_length=100)
    reps: int = Field(ge=1)
    distance_m: float | None = Field(default=None, gt=0)
    duration_sec: int | None = Field(default=None, gt=0)
    avg_pace_sec: int | None = Field(default=None, gt=0)
    avg_hr: int | None = Field(default=None, ge=30, le=230)


class IntervalOut(IntervalCreate):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workout_id: uuid.UUID


class WorkoutCreate(BaseModel):
    week_start_date: date
    scheduled_date: date
    sport: SportType
    workout_type: WorkoutType
    planned_title: str = Field(min_length=1, max_length=150)
    planned_description: str | None = None
    planned_duration_min: int | None = Field(default=None, gt=0)


class WorkoutFeedbackUpdate(BaseModel):
    status: WorkoutStatus | None = None
    actual_duration_sec: int | None = Field(default=None, gt=0)
    actual_distance_m: float | None = Field(default=None, ge=0)
    elevation_gain_m: float | None = Field(default=None, ge=0)
    avg_hr: int | None = Field(default=None, ge=30, le=230)
    rpe: int | None = Field(default=None, ge=1, le=10)
    fatigue_score: int | None = Field(default=None, ge=1, le=10)
    notes: str | None = None
    completed_at: datetime | None = None
    intervals: list[IntervalCreate] | None = None


class WorkoutOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    week_start_date: date
    scheduled_date: date
    sport: SportType
    workout_type: WorkoutType
    planned_title: str
    planned_description: str | None
    planned_duration_min: int | None
    status: WorkoutStatus
    actual_duration_sec: int | None
    actual_distance_m: float | None
    elevation_gain_m: float | None
    avg_hr: int | None
    rpe: int | None
    fatigue_score: int | None
    notes: str | None
    completed_at: datetime | None
    intervals: list[IntervalOut] = []

    @computed_field # type: ignore[prop-decorator]
    @property
    def computed_pace_sec(self) -> float | None:
        if self.actual_duration_sec is None or self.actual_distance_m is None:
            return None
        if self.sport == SportType.run:
            return calc_run_pace_sec_per_km(self.actual_duration_sec, self.actual_distance_m)
        if self.sport == SportType.swim:
            return calc_swim_pace_sec_per_100m(self.actual_duration_sec, self.actual_distance_m)
        return None

    @computed_field # type: ignore[prop-decorator]
    @property
    def computed_speed_kmh(self) -> float | None:
        if self.actual_duration_sec is None or self.actual_distance_m is None:
            return None
        if self.sport == SportType.bike:
            return calc_bike_speed_kmh(self.actual_duration_sec, self.actual_distance_m)
        return None