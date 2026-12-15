"""CTF targets and tactical intel endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.platform import (
    FlagSubmitRequest,
    FlagSubmitResponse,
    IntelResponse,
    TargetsResponse,
)
from app.services.platform import get_intel_data, get_targets_data, submit_ctf_flag

router = APIRouter(tags=["targets", "intel"])
DbSession = Annotated[Session, Depends(get_db)]


@router.get("/targets", response_model=TargetsResponse, summary="List CTF Targets")
def read_targets(db: DbSession) -> TargetsResponse:
    """Return CTF challenges, solve counts, and weekly wargame telemetry."""
    return get_targets_data(db)


@router.post(
    "/targets/submit-flag",
    response_model=FlagSubmitResponse,
    summary="Submit CTF Flag",
)
def post_ctf_flag(
    body: FlagSubmitRequest,
    db: DbSession,
) -> FlagSubmitResponse:
    """Verify a submitted CTF flag and award XP."""
    return submit_ctf_flag(db, body.flag)


@router.get("/intel", response_model=IntelResponse, summary="Get Knowledge Base Briefs")
def read_intel() -> IntelResponse:
    """Return tactical security briefs."""
    return get_intel_data()
