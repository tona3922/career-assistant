from typing import Literal

import structlog
from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.db import SessionDep
from app.core.errors import ServiceUnavailableError

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/health", tags=["health"])


class HealthStatus(BaseModel):
    status: Literal["ok"] = "ok"


@router.get("/live")
def live() -> HealthStatus:
    """The process is running."""
    return HealthStatus()


@router.get("/ready")
def ready(session: SessionDep) -> HealthStatus:
    """The process can also reach its database."""
    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        logger.warning("database_unavailable", error_type=type(exc).__name__)
        raise ServiceUnavailableError("The database is unavailable.") from exc
    return HealthStatus()
