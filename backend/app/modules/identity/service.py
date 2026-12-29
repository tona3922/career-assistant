from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import AppError, ConflictError, NotFoundError
from app.modules.identity.models import User, UserSession
from app.modules.identity.security import (
    hash_password,
    hash_token,
    new_session_token,
    verify_password,
)

SESSION_LIFETIME = timedelta(days=30)
MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 128


class InvalidCredentialsError(AppError):
    status_code = 401
    code = "invalid_credentials"


class InvalidPasswordError(AppError):
    status_code = 422
    code = "invalid_password"


def log_in(session: Session, email: str, password: str) -> tuple[User, str]:
    """Return the user and a new session token. The token is not stored."""
    user = _find_by_email(session, email)
    password_ok = verify_password(password, user.password_hash if user else None)
    if user is None or not password_ok:
        raise InvalidCredentialsError("The email or password is incorrect.")

    now = datetime.now(UTC)
    session.execute(
        delete(UserSession).where(
            UserSession.user_id == user.id, UserSession.expires_at <= now
        )
    )
    token = new_session_token()
    session.add(
        UserSession(
            user_id=user.id,
            token_hash=hash_token(token),
            expires_at=now + SESSION_LIFETIME,
        )
    )
    session.commit()
    return user, token


def log_out(session: Session, token: str) -> None:
    session.execute(
        delete(UserSession).where(UserSession.token_hash == hash_token(token))
    )
    session.commit()


def find_user_by_token(session: Session, token: str) -> User | None:
    return session.scalar(
        select(User)
        .join(UserSession, UserSession.user_id == User.id)
        .where(
            UserSession.token_hash == hash_token(token),
            UserSession.expires_at > datetime.now(UTC),
        )
    )


def create_user(session: Session, email: str, password: str) -> User:
    _check_password(password)
    user = User(email=email, password_hash=hash_password(password))
    session.add(user)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise ConflictError("An account with this email already exists.") from exc
    return user


def set_password(session: Session, email: str, password: str) -> None:
    """Change the password and sign out every browser."""
    _check_password(password)
    user = _find_by_email(session, email)
    if user is None:
        raise NotFoundError("No account has this email.")
    user.password_hash = hash_password(password)
    session.execute(delete(UserSession).where(UserSession.user_id == user.id))
    session.commit()


def _find_by_email(session: Session, email: str) -> User | None:
    return session.scalar(select(User).where(func.lower(User.email) == email.lower()))


def _check_password(password: str) -> None:
    if not MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH:
        raise InvalidPasswordError(
            f"The password must have {MIN_PASSWORD_LENGTH} to "
            f"{MAX_PASSWORD_LENGTH} characters."
        )
