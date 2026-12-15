"""Dashboard and operational status endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.platform import DailyMissionToggleResponse, DashboardResponse, StatusResponse
from app.services.platform import get_dashboard_data, get_status_data, toggle_daily_mission

router = APIRouter(tags=["dashboard"])
DbSession = Annotated[Session, Depends(get_db)]


@router.get("/dashboard", response_model=DashboardResponse, summary="Get Dashboard Overview")
def read_dashboard(db: DbSession) -> DashboardResponse:
    """Return agent stats, active lab, daily protocol, capabilities, and recent events."""
    return get_dashboard_data(db)


@router.post(
    "/dashboard/daily-mission",
    response_model=DailyMissionToggleResponse,
    summary="Toggle Daily Mission",
)
def post_daily_mission(db: DbSession) -> DailyMissionToggleResponse:
    """Accept or disengage the daily protocol mission."""
    return toggle_daily_mission(db)


@router.get("/status", response_model=StatusResponse, summary="Get Operational Status")
def read_status(db: DbSession) -> StatusResponse:
    """Return progression telemetry and full mission logbook."""
    return get_status_data(db)
