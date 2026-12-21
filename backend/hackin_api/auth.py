"""Password authentication and server-side sessions."""

import hashlib
import secrets
from datetime import timedelta
from threading import BoundedSemaphore
from typing import Annotated

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import Cookie, Depends, HTTPException, WebSocketException, status
from fastapi.requests import HTTPConnection
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from hackin_api.database import Database
from hackin_api.models import User, UserSession, utc_now

SESSION_COOKIE = "hackin_session"
SESSION_LIFETIME = timedelta(hours=12)

_hasher = PasswordHasher()
# Each verification needs 64 MiB of memory, so only a few may run at once.
_hash_slots = BoundedSemaphore(2)
# Verified when a username is unknown, so that both cases take equally long.
_DUMMY_HASH = _hasher.hash(secrets.token_hex(16))


def hash_password(password: str) -> str:
    with _hash_slots:
        return _hasher.hash(password)


def authenticate(database: Session, username: str, password: str) -> User | None:
    user = database.scalar(select(User).where(User.username == username))
    try:
        with _hash_slots:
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


def find_user(database: Session, token: str | None) -> User | None:
    """Return the user of a valid session."""
    if not token:
        return None
    session = database.scalar(
        select(UserSession).where(
            UserSession.token_hash == _hash_token(token), UserSession.expires_at > utc_now()
        )
    )
    return session.user if session else None


def current_user(
    database: Database, token: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None
) -> User:
    """Return the signed-in user, or respond with 401."""
    user = find_user(database, token)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in to continue.")
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def reject_cross_origin(connection: HTTPConnection) -> None:
    """Block state-changing requests and WebSockets opened by pages from another origin.

    SameSite cookies are not enough: ports on one host count as the same site,
    so a lab on another local port could otherwise send requests as the player.
    """
    origin = connection.headers.get("origin")
    same_origin = origin is not None and origin.partition("://")[2] == connection.headers.get(
        "host"
    )
    if connection.scope["type"] == "websocket":
        # Browsers always send an origin here, and apply no other cross-origin checks.
        if not same_origin:
            raise WebSocketException(status.WS_1008_POLICY_VIOLATION)
    elif connection.scope["method"] not in ("GET", "HEAD", "OPTIONS"):
        if origin is not None and not same_origin:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Cross-origin requests are not allowed.")
