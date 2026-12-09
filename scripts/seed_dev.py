from datetime import date, datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.checkin import DailyCheckin
from app.models.metric import WorkoutMetric
from app.models.user import User
from app.models.workout import SportType, Workout


def seed_happy_path(db: Session) -> tuple[User, Workout]:
    test_email = "athlete@example.com"

    user = db.execute(
        select(User).where(User.email == test_email)
    ).scalar_one_or_none()

    if user is None:
        user = User(
            email="athlete@example.com",
            hashed_password="fake_hashed_password_dev",
            full_name="Arnau Gonzalez",
            weight_kg=76.5,
            ftp_watts=260,
            threshold_pace_sec_km=270,
            max_hr=190,
        )
        db.add(user)
        db.flush()

        workout = Workout(
            user_id=user.id,
            sport=SportType.bike,
            workout_date=datetime.now(timezone.utc),
            duration_sec=5400,
            distance_m=45000.0,
            elevation_gain_m=620.0,
            rpe=7,
            notes="Rodaje aeróbico con puertos en Romanya",
            metrics=WorkoutMetric(
                avg_power=210.0,
                normalized_power=225.0,
                avg_hr=148,
                max_hr=172,
                cardiac_drift_pct=3.2,
                training_load=88.5,
            ),
        )
        db.add(workout)

        checkin = DailyCheckin(
            user_id=user.id,
            date=date.today(),
            resting_hr=48,
            sleep_quality=4,
            muscle_soreness=2,
        )
        db.add(checkin)
        db.commit()
        db.refresh(user)
        db.refresh(workout)
        print(f"[OK] Datos insertados: {user} | {workout} | {workout.metrics}")
    else:
        workout = user.workouts[0]
        print(f"[INFO] Usuario ya existente: {user} (saltando inserción)")


    return user, workout



def test_constraints(db: Session, user: User, workout: Workout) -> None:
    print("\n--- Probando restricciones en PostgreSQL ---")

    # 1. ForeignKey: user_id inexistente
    try:
        db.add(
            Workout(
                user_id=999999,
                sport=SportType.run,
                workout_date=datetime.now(timezone.utc),
                duration_sec=1800,
                distance_m=5000.0,
            )
        )
        db.commit()
        print("[FALLO] Se permitió un workout con user_id inexistente")
    except IntegrityError:
        db.rollback()
        print("[OK] ForeignKey bloqueó user_id inexistente")

    # 2. CheckConstraint: rpe fuera de rango (1-10)
    try:
        db.add(
            Workout(
                user_id=user.id,
                sport=SportType.swim,
                workout_date=datetime.now(timezone.utc),
                duration_sec=2400,
                distance_m=2000.0,
                rpe=15,
            )
        )
        db.commit()
        print("[FALLO] Se permitió rpe=15")
    except IntegrityError:
        db.rollback()
        print("[OK] CheckConstraint bloqueó rpe=15")

    # 3. UniqueConstraint: segundo check-in del mismo usuario en la misma fecha
    try:
        db.add(
            DailyCheckin(
                user_id=user.id,
                date=date.today(),
                resting_hr=50,
                sleep_quality=3,
                muscle_soreness=3,
            )
        )
        db.commit()
        print("[FALLO] Se permitió un segundo check-in el mismo día")
    except IntegrityError:
        db.rollback()
        print("[OK] UniqueConstraint bloqueó check-in duplicado en la misma fecha")

    # 4. Relación 1-a-1: segundo WorkoutMetric para el mismo workout_id
    try:
        db.add(WorkoutMetric(workout_id=workout.id, avg_hr=150))
        db.commit()
        print("[FALLO] Se permitió duplicar métricas para el mismo workout")
    except IntegrityError:
        db.rollback()
        print("[OK] Primary Key bloqueó métricas duplicadas (relación 1-a-1)")
        



def main() -> None:
    with SessionLocal() as db:
        user, workout = seed_happy_path(db)
        test_constraints(db, user, workout)


if __name__ == "__main__":
    main()