"""Password authentication and server-side sessions."""

import hashlib
import secrets
from datetime import timedelta
from typing import Annotated

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import Cookie, Depends, HTTPException, Request, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from hackin_api.database import Database
from hackin_api.models import User, UserSession, utc_now

SESSION_COOKIE = "hackin_session"
SESSION_LIFETIME = timedelta(hours=12)

_hasher = PasswordHasher()
# Verified when a username is unknown, so that both cases take equally long.
_DUMMY_HASH = _hasher.hash(secrets.token_hex(16))


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def authenticate(database: Session, username: str, password: str) -> User | None:
    user = database.scalar(select(User).where(User.username == username))
    try:
        _hasher.verify(user.password_hash if user else _DUMMY_HASH, password)
    except (VerificationError, InvalidHashError):
        return None
    return user


def _hash_token(token: str) -> bytes:
    # A plain hash is enough because tokens are long and random, unlike passwords.
    return hashlib.sha256(token.encode()).digest()


def create_session(database: Session, user: User) -> str:
    """Create a session and return its token, which is not stored anywhere."""
    now = utc_now()
    database.execute(delete(UserSession).where(UserSession.expires_at <= now))
    token = secrets.token_urlsafe(32)
    database.add(
        UserSession(
            token_hash=_hash_token(token), user_id=user.id, expires_at=now + SESSION_LIFETIME
        )
    )
    database.commit()
    return token


def delete_session(database: Session, token: str) -> None:
    database.execute(delete(UserSession).where(UserSession.token_hash == _hash_token(token)))
    database.commit()


def current_user(
    database: Database, token: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None
) -> User:
    """Return the signed-in user, or respond with 401."""
    if token:
        session = database.scalar(
            select(UserSession).where(
                UserSession.token_hash == _hash_token(token), UserSession.expires_at > utc_now()
            )
        )
        if session:
            return session.user
    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in to continue.")


CurrentUser = Annotated[User, Depends(current_user)]


def reject_cross_origin(request: Request) -> None:
    """Block state-changing requests sent by pages from another origin.

    SameSite cookies are not enough: ports on one host count as the same site,
    so a lab on another local port could otherwise send requests as the player.
    """
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    origin = request.headers.get("origin")
    if origin is not None and origin.partition("://")[2] != request.headers.get("host"):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Cross-origin requests are not allowed.")
