"""Version 1 API router aggregating all v1 endpoints."""

from fastapi import APIRouter

from app.api.v1.endpoints import dashboard, health, labs, targets

api_v1_router = APIRouter()
api_v1_router.include_router(health.router)
api_v1_router.include_router(dashboard.router)
api_v1_router.include_router(labs.router)
api_v1_router.include_router(targets.router)
