"""v0_planned_vs_actual_and_intervals

Revision ID: 21a738433dee
Revises: 118a2ce1ab9d
Create Date: 2026-12-11 22:33:31.243888

"""
from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = '21a738433dee'
down_revision: Union[str, Sequence[str], None] = '118a2ce1ab9d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

workout_type_enum = sa.Enum(
    'easy', 'tempo', 'intervals', 'long', 'race', 'strength', 'other',
    name='workout_type_enum',
)
workout_status_enum = sa.Enum(
    'planned', 'completed', 'skipped', 'modified',
    name='workout_status_enum',
)


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("TRUNCATE TABLE workouts CASCADE")
    op.execute("ALTER TYPE sport_type_enum ADD VALUE IF NOT EXISTS 'strength'")

    workout_type_enum.create(op.get_bind(), checkfirst=True)
    workout_status_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        'workout_intervals',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('workout_id', sa.Integer(), nullable=False),
        sa.Column('label', sa.String(length=250), nullable=False),
        sa.Column('reps', sa.Integer(), nullable=False),
        sa.Column('distance_m', sa.Float(), nullable=True),
        sa.Column('duration_sec', sa.Integer(), nullable=True),
        sa.Column('avg_pace_sec', sa.Integer(), nullable=True),
        sa.Column('avg_hr', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['workout_id'], ['workouts.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_workout_intervals_workout_id'), 'workout_intervals', ['workout_id'], unique=False)

    op.add_column('workouts', sa.Column('week_start_date', sa.Date(), nullable=False))
    op.add_column('workouts', sa.Column('scheduled_date', sa.Date(), nullable=False))
    op.add_column('workouts', sa.Column('workout_type', workout_type_enum, nullable=False))
    op.add_column('workouts', sa.Column('planned_title', sa.String(length=250), nullable=False))
    op.add_column('workouts', sa.Column('planned_description', sa.Text(), nullable=False))
    op.add_column('workouts', sa.Column('planned_duration_min', sa.Integer(), nullable=True))
    op.add_column('workouts', sa.Column('status', workout_status_enum, nullable=False, server_default='planned'))
    op.add_column('workouts', sa.Column('actual_duration_sec', sa.Integer(), nullable=True))
    op.add_column('workouts', sa.Column('actual_distance_m', sa.Float(), nullable=True))
    op.add_column('workouts', sa.Column('avg_hr', sa.Integer(), nullable=True))
    op.add_column('workouts', sa.Column('fatigue_score', sa.Integer(), nullable=True))
    op.add_column('workouts', sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True))

    op.create_check_constraint(
        'check_fatigue_range',
        'workouts',
        'fatigue_score >= 1 AND fatigue_score <= 10',
    )
    op.create_index(op.f('ix_workouts_scheduled_date'), 'workouts', ['scheduled_date'], unique=False)
    op.create_index(op.f('ix_workouts_week_start_date'), 'workouts', ['week_start_date'], unique=False)

    op.drop_column('workouts', 'distance_m')
    op.drop_column('workouts', 'workout_date')
    op.drop_column('workouts', 'duration_sec')
    op.drop_column('workouts', 's3_file_key')


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column('workouts', sa.Column('s3_file_key', sa.VARCHAR(length=255), autoincrement=False, nullable=True))
    op.add_column('workouts', sa.Column('duration_sec', sa.INTEGER(), autoincrement=False, nullable=False))
    op.add_column('workouts', sa.Column('workout_date', postgresql.TIMESTAMP(timezone=True), autoincrement=False, nullable=False))
    op.add_column('workouts', sa.Column('distance_m', sa.DOUBLE_PRECISION(precision=53), autoincrement=False, nullable=False))

    op.drop_index(op.f('ix_workouts_week_start_date'), table_name='workouts')
    op.drop_index(op.f('ix_workouts_scheduled_date'), table_name='workouts')
    op.drop_constraint('check_fatigue_range', 'workouts', type_='check')

    op.drop_column('workouts', 'completed_at')
    op.drop_column('workouts', 'fatigue_score')
    op.drop_column('workouts', 'avg_hr')
    op.drop_column('workouts', 'actual_distance_m')
    op.drop_column('workouts', 'actual_duration_sec')
    op.drop_column('workouts', 'status')
    op.drop_column('workouts', 'planned_duration_min')
    op.drop_column('workouts', 'planned_description')
    op.drop_column('workouts', 'planned_title')
    op.drop_column('workouts', 'workout_type')
    op.drop_column('workouts', 'scheduled_date')
    op.drop_column('workouts', 'week_start_date')

    op.drop_index(op.f('ix_workout_intervals_workout_id'), table_name='workout_intervals')
    op.drop_table('workout_intervals')

    workout_status_enum.drop(op.get_bind(), checkfirst=True)
    workout_type_enum.drop(op.get_bind(), checkfirst=True)