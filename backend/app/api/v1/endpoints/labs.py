"""Interactive training lab catalog and simulation endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.platform import (
    LabDetailResponse,
    LabResetResponse,
    LabsCatalogResponse,
    LabSimulateRequest,
    LabSimulateResponse,
    LabVerifyRequest,
    LabVerifyResponse,
)
from app.services.platform import (
    get_lab_detail,
    get_labs_catalog,
    reset_lab_sandbox,
    simulate_lab,
    verify_lab_patch,
)

router = APIRouter(prefix="/labs", tags=["labs"])
DbSession = Annotated[Session, Depends(get_db)]


@router.get("", response_model=LabsCatalogResponse, summary="List Training Labs")
def list_labs(
    db: DbSession,
    category: str | None = Query(default=None),
    q: str | None = Query(default=None),
) -> LabsCatalogResponse:
    """Return all labs with live unlock/completion state and optional filters."""
    return get_labs_catalog(db, category=category, query=q)


@router.get("/{slug}", response_model=LabDetailResponse, summary="Get Lab Workspace")
def read_lab_detail(slug: str, db: DbSession) -> LabDetailResponse:
    """Return full curriculum, breach simulator config, patch diff, and triage for a lab."""
    return get_lab_detail(db, slug)


@router.post(
    "/{slug}/simulate",
    response_model=LabSimulateResponse,
    summary="Run Lab Breach Simulation",
)
def run_lab_simulation(
    slug: str,
    body: LabSimulateRequest,
    db: DbSession,
) -> LabSimulateResponse:
    """Execute the lab-specific interactive exploit/analysis simulator."""
    return simulate_lab(db, slug, body.payload)


@router.post(
    "/{slug}/verify",
    response_model=LabVerifyResponse,
    summary="Verify Lab Defense Patch",
)
def verify_lab(
    slug: str,
    body: LabVerifyRequest,
    db: DbSession,
) -> LabVerifyResponse:
    """Verify the selected remediation patch and award completion XP."""
    return verify_lab_patch(db, slug, body)


@router.post(
    "/{slug}/reset",
    response_model=LabResetResponse,
    summary="Reset Lab Sandbox",
)
def reset_lab(slug: str, db: DbSession) -> LabResetResponse:
    """Reset the sandbox state and return a clean log line."""
    return reset_lab_sandbox(db, slug)
