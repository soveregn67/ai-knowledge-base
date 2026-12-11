"""Liveness endpoint for the API process."""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class HealthResponse(BaseModel):
    """Minimal liveness response."""

    status: str


@router.get("/health", response_model=HealthResponse, tags=["health"])
async def health_check() -> HealthResponse:
    """Report that the API process can serve requests."""
    return HealthResponse(status="ok")
