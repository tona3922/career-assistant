from typing import Annotated

from fastapi import Depends
from fastapi.security import APIKeyCookie

from app.core.db import SessionDep
from app.core.errors import NotAuthenticatedError
from app.modules.identity import service
from app.modules.identity.models import User

SESSION_COOKIE = "session"

# auto_error=False: we raise our own error, in the shared format.
SessionToken = Annotated[
    str | None, Depends(APIKeyCookie(name=SESSION_COOKIE, auto_error=False))
]


def get_current_user(session: SessionDep, token: SessionToken) -> User:
    user = service.find_user_by_token(session, token) if token else None
    if user is None:
        raise NotAuthenticatedError("Please log in.")
    return user


# Declare a parameter of this type to require login on an endpoint.
CurrentUser = Annotated[User, Depends(get_current_user)]
