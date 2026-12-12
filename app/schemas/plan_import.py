from typing import Literal

from pydantic import BaseModel, Field

from app.models.workout import SportType


class ParsedWorkout(BaseModel):
    day_offset: Literal[0, 1, 2, 3, 4, 5, 6] = Field(
        description="Día de la semana: 0=lunes/dilluns hasta 6=domingo/diumenge."
    )
    sport: SportType = Field(
        description="Deporte principal de la sesión."
    )
    planned_title: str = Field(
        description="Título corto y descriptivo en el idioma original (máx. 5-8 palabras)."
    )
    planned_description: str = Field(
        description="Copia literal del texto original de la sesión, sin resumir, parafrasear ni traducir."
    )
    planned_duration_min: int | None = Field(
        default=None,
        description=(
            "Duración total en minutos. Si viene desglosada en bloques de tiempo explícitos "
            "(ej. 10' + 5x(3'+3') + 10'), súmalos. Devuelve null si solo hay distancia (ej. 2000m) o no hay tiempo."
        ),
    )


class WeeklyPlanParsed(BaseModel):
    workouts: list[ParsedWorkout]