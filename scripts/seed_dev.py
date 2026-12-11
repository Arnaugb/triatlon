from datetime import date, datetime, timedelta, timezone

from sqlalchemy import delete, select

from app.core.database import SessionLocal
from app.models.interval import WorkoutInterval
from app.models.user import User
from app.models.workout import SportType, Workout, WorkoutStatus, WorkoutType


def seed() -> None:
    week_start = date(2026, 12, 7)  # Lunes de la semana actual

    with SessionLocal() as db:
        # 1. Usuario de prueba (idempotente)
        user = db.scalar(select(User).where(User.email == "arnau@test.com"))
        if not user:
            user = User(
                email="arnau@test.com",
                hashed_password="dev_hashed_password_placeholder",
                full_name="Arnau Dev",
                weight_kg=75.0,
                ftp_watts=240,
                threshold_pace_sec_km=240,
                max_hr=192,
            )
            db.add(user)
            db.flush()

        # Limpiar semana 15 si ya existía (CASCADE borra workout_intervals)
        db.execute(
            delete(Workout).where(
                Workout.user_id == user.id,
                Workout.week_start_date == week_start,
            )
        )

        # 2. Semana 15 completa (10 sesiones; domingo descanso)
        workouts = [
            # LUNES
            Workout(
                user_id=user.id,
                week_start_date=week_start,
                scheduled_date=week_start,
                sport=SportType.swim,
                workout_type=WorkoutType.other,
                planned_title="Swim: Xaloc",
                planned_description="Entrenamiento piscina Xaloc.",
                planned_duration_min=60,
            ),
            # Feedback simulado 1: Rodaje completado
            Workout(
                user_id=user.id,
                week_start_date=week_start,
                scheduled_date=week_start,
                sport=SportType.run,
                workout_type=WorkoutType.easy,
                planned_title="Run 30' progressius",
                planned_description="30' progressius, acabant forts.",
                planned_duration_min=30,
                status=WorkoutStatus.completed,
                actual_duration_sec=1840,
                actual_distance_m=6400.0,
                elevation_gain_m=45.0,
                avg_hr=154,
                rpe=6,
                fatigue_score=4,
                notes="Buenas piernas al final, últimos 5' a 4:25/km.",
                completed_at=datetime(2026, 12, 7, 19, 30, tzinfo=timezone.utc),
            ),
            # MARTES
            Workout(
                user_id=user.id,
                week_start_date=week_start,
                scheduled_date=week_start + timedelta(days=1),
                sport=SportType.strength,
                workout_type=WorkoutType.strength,
                planned_title="Força tren inferior i core",
                planned_description="Rutina de força tren inferior (quadriceps, femoral, gluti) i core.",
                planned_duration_min=50,
            ),
            Workout(
                user_id=user.id,
                week_start_date=week_start,
                scheduled_date=week_start + timedelta(days=1),
                sport=SportType.bike,
                workout_type=WorkoutType.easy,
                planned_title="Bici 1h45 suaus",
                planned_description="1h45 suaus.",
                planned_duration_min=105,
            ),
            # MIÉRCOLES
            Workout(
                user_id=user.id,
                week_start_date=week_start,
                scheduled_date=week_start + timedelta(days=2),
                sport=SportType.swim,
                workout_type=WorkoutType.other,
                planned_title="Swim: ent. Xaloc",
                planned_description="Entrenamiento piscina Xaloc.",
                planned_duration_min=60,
            ),
            Workout(
                user_id=user.id,
                week_start_date=week_start,
                scheduled_date=week_start + timedelta(days=2),
                sport=SportType.run,
                workout_type=WorkoutType.tempo,
                planned_title="Run 50' tempo",
                planned_description="50' tempo, ritme còmode, acabant últims 10' forts.",
                planned_duration_min=50,
            ),
            # JUEVES - Feedback simulado 2: Sesión de series con WorkoutInterval
            Workout(
                user_id=user.id,
                week_start_date=week_start,
                scheduled_date=week_start + timedelta(days=3),
                sport=SportType.run,
                workout_type=WorkoutType.intervals,
                planned_title="Run 6x3' pujades + 100m forts",
                planned_description=(
                    "15' escalfament, després 6 × pujades de 3' progressives, "
                    "recuperar baixant + 100m forts, acabar amb 10' suaus."
                ),
                planned_duration_min=55,
                status=WorkoutStatus.completed,
                actual_duration_sec=3420,
                actual_distance_m=9800.0,
                elevation_gain_m=240.0,
                avg_hr=166,
                rpe=8,
                fatigue_score=7,
                notes="Últimas 2 subidas duras de cuádriceps, bien los 100m de transferencia.",
                completed_at=datetime(2026, 12, 10, 18, 45, tzinfo=timezone.utc),
                intervals=[
                    WorkoutInterval(
                        label="pujades 3' progressives",
                        reps=6,
                        distance_m=620.0,
                        duration_sec=180,
                        avg_pace_sec=290,  # 4:50/km en subida
                        avg_hr=178,
                    ),
                    WorkoutInterval(
                        label="100m forts",
                        reps=6,
                        distance_m=100.0,
                        duration_sec=19,
                        avg_pace_sec=190,  # 3:10/km
                        avg_hr=172,
                    ),
                ],
            ),
            # VIERNES
            Workout(
                user_id=user.id,
                week_start_date=week_start,
                scheduled_date=week_start + timedelta(days=4),
                sport=SportType.strength,
                workout_type=WorkoutType.strength,
                planned_title="Força",
                planned_description="Sessió de força.",
                planned_duration_min=45,
            ),
            Workout(
                user_id=user.id,
                week_start_date=week_start,
                scheduled_date=week_start + timedelta(days=4),
                sport=SportType.run,
                workout_type=WorkoutType.easy,
                planned_title="Run 30' fàcils post-força",
                planned_description="Run després de la força, 30' fàcils.",
                planned_duration_min=30,
            ),
            # SÁBADO
            Workout(
                user_id=user.id,
                week_start_date=week_start,
                scheduled_date=week_start + timedelta(days=5),
                sport=SportType.bike,
                workout_type=WorkoutType.long,
                planned_title="Tirada llarga bici 2h30 (70km)",
                planned_description="Tirada llarga de bici: 2h30 (70kms) recorregut variat amb algun port.",
                planned_duration_min=150,
            ),
        ]

        db.add_all(workouts)
        db.commit()
        print(f"Seed completado: usuario {user.email} + {len(workouts)} entrenamientos (semana {week_start}).")


if __name__ == "__main__":
    seed()