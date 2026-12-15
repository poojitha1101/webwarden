"""Export ORM models for Alembic metadata discovery."""

from app.models.base import Base
from app.models.lab import ActivityEvent, AgentProfile, ChallengeSolve, LabProgress

__all__ = [
    "ActivityEvent",
    "AgentProfile",
    "Base",
    "ChallengeSolve",
    "LabProgress",
]
