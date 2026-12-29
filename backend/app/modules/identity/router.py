import structlog
from fastapi import APIRouter, Request, Response, status

from app.core.config import Settings
from app.core.db import SessionDep
from app.modules.identity import service
from app.modules.identity.dependencies import SESSION_COOKIE, CurrentUser, SessionToken
from app.modules.identity.models import User
from app.modules.identity.schemas import LoginRequest, UserRead

logger = structlog.get_logger(__name__)
router = APIRouter(prefix="/auth", tags=["identity"])


@router.post("/login", response_model=UserRead)
def log_in(
    body: LoginRequest, request: Request, response: Response, session: SessionDep
) -> User:
    try:
        user, token = service.log_in(
            session, body.email, body.password.get_secret_value()
        )
    except service.InvalidCredentialsError:
        logger.warning("login_failed")
        raise
    logger.info("login_succeeded", user_id=str(user.id))
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=int(service.SESSION_LIFETIME.total_seconds()),
        httponly=True,
        samesite="lax",
        secure=_use_secure_cookie(request),
    )
    return user


@router.get("/me", response_model=UserRead)
def me(user: CurrentUser) -> User:
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def log_out(
    request: Request, response: Response, session: SessionDep, token: SessionToken
) -> None:
    if token:
        service.log_out(session, token)
    response.delete_cookie(
        SESSION_COOKIE,
        httponly=True,
        samesite="lax",
        secure=_use_secure_cookie(request),
    )


def _use_secure_cookie(request: Request) -> bool:
    # Local development has no HTTPS.
    settings: Settings = request.app.state.settings
    return settings.environment == "production"
