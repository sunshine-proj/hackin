"""HTTP routes for sessions and the challenge catalog."""

from typing import Annotated

import structlog
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, ConfigDict, Field, SecretStr

from hackin_api import auth, catalog
from hackin_api.auth import CurrentUser, current_user
from hackin_api.database import Database
from hackin_api.models import Challenge, User

log = structlog.get_logger(__name__)

public = APIRouter(prefix="/api")
# Everything on this router requires a session; add new routes here by default.
protected = APIRouter(prefix="/api", dependencies=[Depends(current_user)])


class ResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Credentials(BaseModel):
    username: Annotated[str, Field(min_length=1, max_length=32)]
    password: Annotated[SecretStr, Field(min_length=1, max_length=256)]


class UserResponse(ResponseModel):
    username: str
    role: str


class ChallengeSummary(ResponseModel):
    id: str
    name: str
    category: str
    difficulty: str
    description: str
    points: int
    estimated_minutes: int


class ObjectiveResponse(ResponseModel):
    id: str
    type: str
    title: str
    description: str
    points: int
    required: bool


class HintResponse(ResponseModel):
    """A hint that has not been revealed, so its text is left out."""

    id: str
    objective_id: str | None
    cost: int


class ChallengeDetail(ChallengeSummary):
    learning_objectives: list[str]
    prerequisites: list[str]
    objectives_ordered: bool
    objectives: list[ObjectiveResponse]
    hints: list[HintResponse]
    guide: str


@public.post("/session", response_model=UserResponse)
def sign_in(
    credentials: Credentials, request: Request, response: Response, database: Database
) -> User:
    """Sign in and set the session cookie."""
    username = credentials.username.lower()
    state = request.app.state
    # The overall limit also bounds the cost of password hashing.
    if not state.login_limit_overall.attempt("all") or not state.login_limit_per_user.attempt(
        username
    ):
        log.warning("login_rate_limited")
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS, "Too many attempts. Try again in a few minutes."
        )
    user = auth.authenticate(database, username, credentials.password.get_secret_value())
    if user is None:
        log.warning("login_failed")
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong username or password.")
    state.login_limit_per_user.reset(username)
    token = auth.create_session(database, user)
    log.info("login_succeeded", user_id=str(user.id))
    response.set_cookie(
        auth.SESSION_COOKIE,
        token,
        max_age=int(auth.SESSION_LIFETIME.total_seconds()),
        path="/api",
        httponly=True,
        samesite="strict",
    )
    return user


@protected.get("/session", response_model=UserResponse)
def get_session(user: CurrentUser) -> User:
    """Return the signed-in user."""
    return user


@protected.delete("/session", status_code=status.HTTP_204_NO_CONTENT)
def sign_out(
    response: Response,
    database: Database,
    token: Annotated[str, Cookie(alias=auth.SESSION_COOKIE)],
) -> None:
    """Sign out and invalidate the session."""
    auth.delete_session(database, token)
    response.delete_cookie(auth.SESSION_COOKIE, path="/api", httponly=True, samesite="strict")


@protected.get("/challenges", response_model=list[ChallengeSummary])
def list_challenges(database: Database) -> list[Challenge]:
    return list(catalog.list_published(database))


@protected.get("/challenges/{challenge_id}", response_model=ChallengeDetail)
def get_challenge(challenge_id: str, database: Database) -> Challenge:
    challenge = catalog.get_published(database, challenge_id)
    if challenge is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Challenge not found.")
    return challenge
