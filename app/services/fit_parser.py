from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum
from pathlib import Path
from typing import Any

import pandas as pd
from garmin_fit_sdk import Decoder, Stream
from pydantic import BaseModel, Field, field_validator

from app.models.workout import SportType


# ESTRUCTURAS DE DATOS

# Excepción propia --> lanzamos un error controlado (sabemos de donde viene)
class FitParseError(Exception):
    """Error de dominio al decodificar o validar un archivo .FIT."""


GARMIN_SPORT_MAP: dict[str, SportType] = {
    "swimming": SportType.swim,
    "cycling": SportType.bike,
    "running": SportType.run,
}

RECORD_COLUMNS = ["timestamp", "power", "heart_rate", "speed", "altitude", "cadence"]
NUMERIC_COLUMNS = ["power", "heart_rate", "speed", "altitude", "cadence"]


# Validamos los metadatos de la sesión
class FitSessionSummary(BaseModel):
    sport: SportType
    workout_date: datetime
    duration_sec: int = Field(ge=0)
    distance_m: float = Field(ge=0.0)
    elevation_gain_m: float = Field(default=0.0, ge=0.0)

    @field_validator("workout_date")
    @classmethod
    def ensure_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


# Contenedor inmutable que empaqueta el resumen validado & tabla con telemetría
@dataclass(frozen=True)
class ParsedFitWorkout:
    summary: FitSessionSummary
    records: pd.DataFrame




# FUNCIONES PÚBLICAS


# Comprueba que el archivo exista y le pasa los bytes a parse_fit_bytes
def parse_fit_file(file_path: Path | str) -> list[ParsedFitWorkout]:
    """Punto de entrada para archivos locales (scripts y tests)."""
    path = Path(file_path)
    if not path.is_file():
        raise FitParseError(f"Archivo no encontrado: {path}")
    return parse_fit_bytes(path.read_bytes())


# Orquestrador principal --> parseamos los bytes por el SDK de Garmin
def parse_fit_bytes(data: bytes) -> list[ParsedFitWorkout]:
    """Punto de entrada principal (FastAPI UploadFile / AWS S3)."""
    if not data:
        raise FitParseError("El archivo .FIT está vacío.")

    stream = Stream.from_byte_array(bytearray(data))
    decoder = Decoder(stream)
    messages, errors = decoder.read()

    if errors:
        raise FitParseError(f"Errores del SDK al leer .FIT: {errors}")

    sessions = messages.get("session_mesgs", [])
    if not sessions:
        raise FitParseError("El archivo .FIT no contiene mensajes 'session'.")

    # contruimos el df
    raw_records = messages.get("record_mesgs", [])
    base_df = _normalize_records(raw_records)

    parsed_workouts: list[ParsedFitWorkout] = []
    for session in sessions:
        summary = _parse_session(session)
        session_df = _slice_and_clean_records(
            base_df=base_df,
            start_time=summary.workout_date,
            end_time=_to_utc(session.get("timestamp")),
            sport=summary.sport,
        )
        parsed_workouts.append(ParsedFitWorkout(summary=summary, records=session_df))

    return parsed_workouts



# FUNCIONES PRIVADAS
def _parse_session(session: Mapping[str, Any]) -> FitSessionSummary:
    raw_sport = str(session.get("sport", "")).lower()
    sport = GARMIN_SPORT_MAP.get(raw_sport)
    if sport is None:
        raise FitParseError(f"Deporte no soportado: '{raw_sport}'")

    start_time = session.get("start_time")
    if not isinstance(start_time, datetime):
        raise FitParseError("La sesión no tiene un 'start_time' válido.")

    duration = session.get("total_moving_time") or session.get("total_timer_time") or 0
    distance = session.get("total_distance") or 0.0
    ascent = session.get("total_ascent") or 0.0

    return FitSessionSummary(
        sport=sport,
        workout_date=start_time,
        duration_sec=int(round(duration)),
        distance_m=float(distance),
        elevation_gain_m=float(ascent),
    )


def _normalize_records(records: Sequence[Mapping[str, Any]]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame(columns=NUMERIC_COLUMNS).set_index(
            pd.DatetimeIndex([], name="timestamp", tz="UTC")
        )

    df = pd.DataFrame(records)

    if "enhanced_speed" in df.columns:
        df["speed"] = df["enhanced_speed"].combine_first(df.get("speed"))
    if "enhanced_altitude" in df.columns:
        df["altitude"] = df["enhanced_altitude"].combine_first(df.get("altitude"))

    df = df.reindex(columns=RECORD_COLUMNS).dropna(subset=["timestamp"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df.sort_values("timestamp").set_index("timestamp")


def _slice_and_clean_records(
    base_df: pd.DataFrame,
    start_time: datetime,
    end_time: datetime | None,
    sport: SportType,
) -> pd.DataFrame:
    if base_df.empty:
        return base_df.copy()


    mask = base_df.index >= start_time
    if end_time is not None:
        mask &= base_df.index <= end_time
    df = base_df.loc[mask].copy()

    if sport == SportType.run and "cadence" in df.columns:
        df["cadence"] = df["cadence"] * 2

    df[NUMERIC_COLUMNS] = df[NUMERIC_COLUMNS].interpolate(method="time", limit=5)
    return df


def _to_utc(dt: Any) -> datetime | None:
    if not isinstance(dt, datetime):
        return None
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)