import hashlib
import secrets
from functools import lru_cache

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    """Check a password. Pass None when the account doesn't exist.

    The None case still does a full hash check, so response time doesn't reveal
    which emails have accounts.
    """
    try:
        _hasher.verify(password_hash or _dummy_hash(), password)
    except VerifyMismatchError:
        return False
    return password_hash is not None


@lru_cache
def _dummy_hash() -> str:
    return _hasher.hash(secrets.token_urlsafe())


def new_session_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> bytes:
    # A fast hash is fine: unlike a password, a random token can't be guessed.
    return hashlib.sha256(token.encode()).digest()
