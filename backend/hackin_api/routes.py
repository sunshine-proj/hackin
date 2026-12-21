"""HTTP routes for sessions, the challenge catalog, and lab instances."""

from datetime import datetime
from typing import Annotated

import structlog
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, ConfigDict, Field, SecretStr

from hackin_api import auth, catalog, instances
from hackin_api.auth import CurrentUser, current_user
from hackin_api.database import Database
from hackin_api.instances import InstanceConflict, InstanceLimits
from hackin_api.models import Challenge, Instance, InstanceState, User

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


class Catalog(BaseModel):
    # Why the player cannot start any lab right now, or null if they can.
    start_blocker: str | None
    challenges: list[ChallengeSummary]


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


ERROR_MESSAGES = {
    "image_unavailable": "A lab image could not be downloaded or built.",
    "provisioner_unavailable": "The lab service could not be reached.",
    "startup_timeout": "The lab took too long to start.",
    "unhealthy": "A lab service stopped working while starting.",
}


class InstanceResponse(BaseModel):
    id: str
    challenge_id: str
    challenge_name: str
    state: str
    error: str | None
    url: str | None
    expires_at: datetime | None


def describe_instance(instance: Instance, limits: InstanceLimits) -> InstanceResponse:
    error = None
    if instance.error:
        error = ERROR_MESSAGES.get(instance.error, "The lab could not be started.")
    url = None
    if instance.state == InstanceState.RUNNING:
        url = f"http://{instance.id}.localhost:{limits.labs_port}/"
    return InstanceResponse(
        id=instance.id,
        challenge_id=instance.challenge_id,
        challenge_name=instance.challenge.name,
        state=instance.state,
        error=error,
        url=url,
        expires_at=instance.expires_at,
    )


def get_limits(request: Request) -> InstanceLimits:
    limits: InstanceLimits = request.app.state.limits
    return limits


Limits = Annotated[InstanceLimits, Depends(get_limits)]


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


@protected.get("/challenges")
def list_challenges(user: CurrentUser, database: Database, limits: Limits) -> Catalog:
    return Catalog(
        start_blocker=instances.start_blocker(database, user, limits),
        challenges=[
            ChallengeSummary.model_validate(challenge)
            for challenge in catalog.list_published(database)
        ],
    )


@protected.get("/challenges/{challenge_id}", response_model=ChallengeDetail)
def get_challenge(challenge_id: str, database: Database) -> Challenge:
    challenge = catalog.get_published(database, challenge_id)
    if challenge is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Challenge not found.")
    return challenge


@protected.post("/challenges/{challenge_id}/instances", status_code=status.HTTP_202_ACCEPTED)
def start_instance(
    challenge_id: str, user: CurrentUser, database: Database, limits: Limits
) -> InstanceResponse:
    """Begin starting a lab. Poll the instance to see when it is running."""
    challenge = catalog.get_published(database, challenge_id)
    if challenge is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Challenge not found.")
    try:
        instance = instances.create(database, user, challenge, limits)
    except InstanceConflict as error:
        raise HTTPException(status.HTTP_409_CONFLICT, str(error)) from None
    return describe_instance(instance, limits)


@protected.get("/instances")
def list_instances(user: CurrentUser, database: Database, limits: Limits) -> list[InstanceResponse]:
    """Return the player's active instances."""
    return [describe_instance(i, limits) for i in instances.list_active(database, user)]


def owned_instance(instance_id: str, user: CurrentUser, database: Database) -> Instance:
    instance = instances.get_for(database, user, instance_id)
    if instance is None:
        # The same answer for other players' instances, so that IDs cannot be probed.
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Instance not found.")
    return instance


OwnedInstance = Annotated[Instance, Depends(owned_instance)]


@protected.get("/instances/{instance_id}")
def get_instance(instance: OwnedInstance, limits: Limits) -> InstanceResponse:
    return describe_instance(instance, limits)


@protected.post("/instances/{instance_id}/stop", status_code=status.HTTP_202_ACCEPTED)
def stop_instance(
    instance: OwnedInstance, user: CurrentUser, database: Database, limits: Limits
) -> InstanceResponse:
    """Begin removing a lab. Safe to repeat."""
    instances.request_stop(database, user, instance)
    return describe_instance(instance, limits)


@protected.post("/instances/{instance_id}/reset", status_code=status.HTTP_202_ACCEPTED)
def reset_instance(
    instance: OwnedInstance, user: CurrentUser, database: Database, limits: Limits
) -> InstanceResponse:
    """Begin recreating a running lab in its original state."""
    try:
        instances.request_reset(database, user, instance)
    except InstanceConflict as error:
        raise HTTPException(status.HTTP_409_CONFLICT, str(error)) from None
    return describe_instance(instance, limits)
