"""HTTP routes for sessions, the catalog, lab instances, and playing challenges."""

from datetime import datetime
from typing import Annotated

import structlog
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, ConfigDict, Field, SecretStr

from hackin_api import auth, catalog, instances, play
from hackin_api.auth import CurrentUser, current_user
from hackin_api.database import Database
from hackin_api.instances import InstanceConflict, InstanceLimits
from hackin_api.models import Challenge, Instance, InstanceState, User
from hackin_api.play import ChallengeProgress, PlayConflict, SubmissionResult
from hackin_challenges import FLAG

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
    completed_ids: list[str]


class ObjectiveResponse(ResponseModel):
    id: str
    type: str
    title: str
    description: str
    points: int
    required: bool
    completed: bool
    # The title of the objective that has to be completed first, or null.
    blocked_by: str | None


class HintResponse(BaseModel):
    id: str
    objective_id: str | None
    # What revealing the hint costs now.
    cost: int
    # Null until the player reveals the hint.
    text: str | None


class ChallengeDetail(ChallengeSummary):
    learning_objectives: list[str]
    prerequisites: list[str]
    objectives_ordered: bool
    objectives: list[ObjectiveResponse]
    hints: list[HintResponse]
    guide: str
    completed: bool


class FlagSubmission(BaseModel):
    flag: Annotated[str, Field(max_length=200)]


class Score(BaseModel):
    total: int
    completed_challenges: int


ERROR_MESSAGES = {
    "lab_lost": "The lab stopped working. Start it again.",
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
    # How to reach the lab: at its URL, or through the terminal endpoint.
    access: str
    url: str | None
    expires_at: datetime | None


def describe_instance(instance: Instance, limits: InstanceLimits) -> InstanceResponse:
    error = None
    if instance.error:
        error = ERROR_MESSAGES.get(instance.error, "The lab could not be started.")
    url = None
    if instance.state == InstanceState.RUNNING and instance.challenge.access == "http":
        url = f"http://{instance.id}.localhost:{limits.labs_port}/"
    return InstanceResponse(
        id=instance.id,
        challenge_id=instance.challenge_id,
        challenge_name=instance.challenge.name,
        state=instance.state,
        error=error,
        access=instance.challenge.access,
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
        completed_ids=[
            progress.challenge_id
            for progress in play.get_progress(database, user)
            if progress.completed
        ],
    )


def published_challenge(challenge_id: str, database: Database) -> Challenge:
    challenge = catalog.get_published(database, challenge_id)
    if challenge is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Challenge not found.")
    return challenge


PublishedChallenge = Annotated[Challenge, Depends(published_challenge)]


@protected.get("/challenges/{challenge_id}")
def get_challenge(
    challenge: PublishedChallenge, user: CurrentUser, database: Database
) -> ChallengeDetail:
    """Return a challenge together with the player's progress in it."""
    completed = play.completed_objectives(database, user, challenge)
    revealed = play.revealed_hints(database, user, challenge)
    objectives = []
    for objective in challenge.objectives:
        blocker = play.blocking_objective(challenge, objective, completed)
        objectives.append(
            ObjectiveResponse(
                id=objective.id,
                type=objective.type,
                title=objective.title,
                description=objective.description,
                points=objective.points,
                required=objective.required,
                completed=objective.id in completed,
                blocked_by=blocker.title if blocker else None,
            )
        )
    hints = [
        HintResponse(
            id=hint.id,
            objective_id=hint.objective_id,
            cost=play.hint_cost(challenge, hint, completed),
            text=hint.text if hint.id in revealed else None,
        )
        for hint in challenge.hints
    ]
    return ChallengeDetail(
        **ChallengeSummary.model_validate(challenge).model_dump(),
        learning_objectives=challenge.learning_objectives,
        prerequisites=challenge.prerequisites,
        objectives_ordered=challenge.objectives_ordered,
        objectives=objectives,
        hints=hints,
        guide=challenge.guide,
        completed=play.is_complete(challenge, completed),
    )


@protected.post(
    "/challenges/{challenge_id}/hints/{hint_id}/reveal", status_code=status.HTTP_204_NO_CONTENT
)
def reveal_hint(
    hint_id: str, challenge: PublishedChallenge, user: CurrentUser, database: Database
) -> None:
    """Reveal a hint and deduct its cost once. The challenge then includes its text."""
    hint = next((hint for hint in challenge.hints if hint.id == hint_id), None)
    if hint is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Hint not found.")
    play.reveal_hint(database, user, challenge, hint)


def limit_starts(request: Request, user: CurrentUser) -> None:
    """Limit how often a player can make the platform create containers."""
    if not request.app.state.start_limit.attempt(str(user.id)):
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS, "Too many starts. Try again in a few minutes."
        )


@protected.post(
    "/challenges/{challenge_id}/instances",
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(limit_starts)],
)
def start_instance(
    challenge: PublishedChallenge, user: CurrentUser, database: Database, limits: Limits
) -> InstanceResponse:
    """Begin starting a lab. Poll the instance to see when it is running."""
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


@protected.post(
    "/instances/{instance_id}/reset",
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(limit_starts)],
)
def reset_instance(
    instance: OwnedInstance, user: CurrentUser, database: Database, limits: Limits
) -> InstanceResponse:
    """Begin recreating a running lab in its original state."""
    try:
        instances.request_reset(database, user, instance)
    except InstanceConflict as error:
        raise HTTPException(status.HTTP_409_CONFLICT, str(error)) from None
    return describe_instance(instance, limits)


@protected.post("/instances/{instance_id}/objectives/{objective_id}/submit")
def submit_flag(
    objective_id: str,
    submission: FlagSubmission,
    request: Request,
    instance: OwnedInstance,
    user: CurrentUser,
    database: Database,
) -> SubmissionResult:
    """Check a flag. The first correct one for an objective awards its points."""
    # Administrators can control other players' labs, but not earn points in them.
    objectives = instance.challenge.objectives if instance.user_id == user.id else []
    objective = next((o for o in objectives if o.id == objective_id), None)
    if objective is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Objective not found.")
    if not request.app.state.submission_limit.attempt(str(user.id)):
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS, "Too many attempts. Wait a minute and try again."
        )
    flag = submission.flag.strip()
    if not FLAG.fullmatch(flag):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "A flag looks like HACKIN{...}.")
    try:
        return play.submit_flag(
            database, user, instance, objective, flag, request.app.state.validators
        )
    except PlayConflict as error:
        raise HTTPException(status.HTTP_409_CONFLICT, str(error)) from None


@protected.get("/me/progress")
def get_progress(user: CurrentUser, database: Database) -> list[ChallengeProgress]:
    """Return progress in every challenge the player has begun."""
    return play.get_progress(database, user)


@protected.get("/me/score")
def get_score(user: CurrentUser, database: Database) -> Score:
    progress = play.get_progress(database, user)
    return Score(
        total=sum(challenge.score for challenge in progress),
        completed_challenges=sum(challenge.completed for challenge in progress),
    )
