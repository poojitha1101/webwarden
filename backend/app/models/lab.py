"""Database models for agent profile, lab progress, challenge solves, and activity."""

from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class AgentProfile(Base):
    """Persistent learner profile and progression stats."""

    __tablename__ = "agent_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    callsign: Mapped[str] = mapped_column(String(64), default="AGENT_K09")
    rank_title: Mapped[str] = mapped_column(String(64), default="SENIOR ANALYST")
    xp: Mapped[int] = mapped_column(Integer, default=14850)
    xp_today: Mapped[int] = mapped_column(Integer, default=350)
    level: Mapped[int] = mapped_column(Integer, default=7)
    level_xp: Mapped[int] = mapped_column(Integer, default=3700)
    level_xp_target: Mapped[int] = mapped_column(Integer, default=5000)
    accuracy_rate: Mapped[float] = mapped_column(default=94.2)
    streak_days: Mapped[int] = mapped_column(Integer, default=12)
    global_rank: Mapped[int] = mapped_column(Integer, default=42)
    daily_mission_accepted: Mapped[bool] = mapped_column(Boolean, default=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow
    )


class LabProgress(Base):
    """Per-lab completion and simulation run state."""

    __tablename__ = "lab_progress"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    status: Mapped[str] = mapped_column(String(32), default="unlocked")
    progress_percent: Mapped[int] = mapped_column(Integer, default=0)
    nodes_completed: Mapped[int] = mapped_column(Integer, default=0)
    nodes_total: Mapped[int] = mapped_column(Integer, default=20)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    exploited: Mapped[bool] = mapped_column(Boolean, default=False)
    patched: Mapped[bool] = mapped_column(Boolean, default=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ChallengeSolve(Base):
    """Tracks solved CTF challenges."""

    __tablename__ = "challenge_solves"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    challenge_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    solved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class ActivityEvent(Base):
    """Recent tactical telemetry events shown on dashboard and status logbook."""

    __tablename__ = "activity_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    timestamp_label: Mapped[str] = mapped_column(String(32))
    badge: Mapped[str] = mapped_column(String(32))
    badge_tone: Mapped[str] = mapped_column(String(16), default="volt")
    description: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
