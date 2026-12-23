"""HTTP routes for sessions, the catalog, lab instances, and playing challenges."""

from datetime import datetime
from typing import Annotated

import structlog
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, ConfigDict, Field, SecretStr
from sqlalchemy import select

from hackin_api import achievements, auth, catalog, instances, levels, play
from hackin_api.achievements import Achievements
from hackin_api.auth import CurrentUser, current_user
from hackin_api.database import Database
from hackin_api.instances import InstanceConflict, InstanceLimits
from hackin_api.models import Challenge, Instance, InstanceState, Objective, User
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
    tags: list[str]
    difficulty: str
    description: str
    points: int
    estimated_minutes: int
    # The name of the level to complete first, or null if the challenge is open.
    locked_by: str | None = None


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
    # False while an administrator previews a challenge that players cannot see.
    published: bool


class FlagSubmission(BaseModel):
    flag: Annotated[str, Field(max_length=200)]


class Score(BaseModel):
    total: int
    completed_challenges: int


class LeaderboardEntry(BaseModel):
    # Players with the same total share a place.
    place: int
    username: str
    title: str
    total: int
    completed_challenges: int
    is_you: bool


class PathChallenge(BaseModel):
    id: str
    name: str
    difficulty: str
    points: int
    completed: bool
    locked_by: str | None


class PathResponse(BaseModel):
    id: str
    name: str
    description: str
    # True for a game: each level opens once the one before it is completed.
    locked: bool
    challenges: list[PathChallenge]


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


def get_blockers(request: Request, user: CurrentUser, database: Database) -> dict[str, Challenge]:
    """Map each challenge that is locked for this user to the level to complete first."""
    return levels.blockers_for(database, user, request.app.state.catalog.paths)


Blockers = Annotated[dict[str, Challenge], Depends(get_blockers)]


def summarize(challenge: Challenge, blockers: dict[str, Challenge]) -> ChallengeSummary:
    blocker = blockers.get(challenge.id)
    return ChallengeSummary.model_validate(challenge).model_copy(
        update={"locked_by": blocker.name if blocker else None}
    )


def refuse_if_locked(challenge_id: str, blockers: dict[str, Challenge]) -> None:
    blocker = blockers.get(challenge_id)
    if blocker is not None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, f"Complete {blocker.name} first.")


@protected.get("/challenges")
def list_challenges(
    user: CurrentUser, database: Database, limits: Limits, blockers: Blockers
) -> Catalog:
    return Catalog(
        start_blocker=instances.start_blocker(database, user, limits),
        challenges=[
            summarize(challenge, blockers) for challenge in catalog.list_published(database)
        ],
        completed_ids=[
            progress.challenge_id
            for progress in play.get_progress(database, user)
            if progress.completed
        ],
    )


def visible_challenge(challenge_id: str, user: CurrentUser, database: Database) -> Challenge:
    challenge = catalog.get_challenge(database, user, challenge_id)
    if challenge is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Challenge not found.")
    return challenge


VisibleChallenge = Annotated[Challenge, Depends(visible_challenge)]


def unlocked_challenge(challenge: VisibleChallenge, blockers: Blockers) -> Challenge:
    refuse_if_locked(challenge.id, blockers)
    return challenge


UnlockedChallenge = Annotated[Challenge, Depends(unlocked_challenge)]


@protected.get("/challenges/{challenge_id}")
def get_challenge(
    challenge: VisibleChallenge, user: CurrentUser, database: Database, blockers: Blockers
) -> ChallengeDetail:
    """Return a challenge together with the player's progress in it.

    A locked level leaves out its guide, objectives, and hints.
    """
    summary = summarize(challenge, blockers)
    published = challenge.published if challenge.publication is None else challenge.publication
    if summary.locked_by is not None:
        return ChallengeDetail(
            **summary.model_dump(),
            learning_objectives=challenge.learning_objectives,
            prerequisites=challenge.prerequisites,
            objectives_ordered=challenge.objectives_ordered,
            objectives=[],
            hints=[],
            guide="",
            completed=False,
            published=published,
        )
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
        **summary.model_dump(),
        learning_objectives=challenge.learning_objectives,
        prerequisites=challenge.prerequisites,
        objectives_ordered=challenge.objectives_ordered,
        objectives=objectives,
        hints=hints,
        guide=challenge.guide,
        completed=play.is_complete(challenge, completed),
        published=published,
    )


@protected.post(
    "/challenges/{challenge_id}/hints/{hint_id}/reveal", status_code=status.HTTP_204_NO_CONTENT
)
def reveal_hint(
    hint_id: str, challenge: UnlockedChallenge, user: CurrentUser, database: Database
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
    challenge: UnlockedChallenge, user: CurrentUser, database: Database, limits: Limits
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


def owned_objective(
    objective_id: str, instance: OwnedInstance, user: CurrentUser, blockers: Blockers
) -> Objective:
    # A lab started before the level was locked, for example by a new path, earns nothing.
    refuse_if_locked(instance.challenge_id, blockers)
    # Administrators can control other players' labs, but not earn points in them.
    objectives = instance.challenge.objectives if instance.user_id == user.id else []
    objective = next((o for o in objectives if o.id == objective_id), None)
    if objective is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Objective not found.")
    return objective


OwnedObjective = Annotated[Objective, Depends(owned_objective)]


def limit_submissions(request: Request, user: CurrentUser) -> None:
    if not request.app.state.submission_limit.attempt(str(user.id)):
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS, "Too many attempts. Wait a minute and try again."
        )


@protected.post(
    "/instances/{instance_id}/objectives/{objective_id}/submit",
    dependencies=[Depends(limit_submissions)],
)
def submit_flag(
    submission: FlagSubmission,
    request: Request,
    instance: OwnedInstance,
    objective: OwnedObjective,
    user: CurrentUser,
    database: Database,
) -> SubmissionResult:
    """Check a flag. The first correct one for an objective awards its points."""
    flag = submission.flag.strip()
    if not FLAG.fullmatch(flag):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "A flag looks like HACKIN{...}.")
    validators = request.app.state.catalog.validators
    try:
        return play.submit_flag(database, user, instance, objective, flag, validators)
    except PlayConflict as error:
        raise HTTPException(status.HTTP_409_CONFLICT, str(error)) from None


@protected.post(
    "/instances/{instance_id}/objectives/{objective_id}/check",
    dependencies=[Depends(limit_submissions)],
)
def check_objective(
    request: Request,
    instance: OwnedInstance,
    objective: OwnedObjective,
    user: CurrentUser,
    database: Database,
) -> SubmissionResult:
    """Inspect the lab to decide whether an objective without a flag is met."""
    state = request.app.state
    try:
        return play.submit_check(
            database,
            user,
            instance,
            objective,
            state.provisioner.run_check,
            state.catalog.validators,
        )
    except PlayConflict as error:
        raise HTTPException(status.HTTP_409_CONFLICT, str(error)) from None


@protected.get("/paths")
def list_paths(
    request: Request, user: CurrentUser, database: Database, blockers: Blockers
) -> list[PathResponse]:
    """Return the learning paths with the player's progress."""
    visible = {challenge.id: challenge for challenge in catalog.list_published(database)}
    completed = {p.challenge_id for p in play.get_progress(database, user) if p.completed}
    paths = []
    for path in request.app.state.catalog.paths:
        challenges = [visible[i] for i in path.challenges if i in visible]
        if challenges:
            paths.append(
                PathResponse(
                    id=path.id,
                    name=path.name,
                    description=path.description,
                    locked=path.locked,
                    challenges=[
                        PathChallenge(
                            id=challenge.id,
                            name=challenge.name,
                            difficulty=challenge.difficulty,
                            points=challenge.points,
                            completed=challenge.id in completed,
                            locked_by=blockers[challenge.id].name
                            if challenge.id in blockers
                            else None,
                        )
                        for challenge in challenges
                    ],
                )
            )
    return paths


@protected.get("/leaderboard")
def get_leaderboard(user: CurrentUser, database: Database) -> list[LeaderboardEntry]:
    """Return every player who has made progress, best first."""
    names = {row.id: row.username for row in database.scalars(select(User))}
    scores = [
        (sum(p.score for p in progress), sum(p.completed for p in progress), names[user_id])
        for user_id, progress in play.get_all_progress(database).items()
    ]
    scores.sort(key=lambda score: (-score[0], score[2]))
    totals = [total for total, _, _ in scores]
    return [
        LeaderboardEntry(
            place=totals.index(total) + 1,
            username=username,
            title=achievements.get_title(total),
            total=total,
            completed_challenges=completed,
            is_you=username == user.username,
        )
        for total, completed, username in scores
    ]


@protected.get("/me/achievements")
def get_achievements(user: CurrentUser, database: Database) -> Achievements:
    return achievements.get_achievements(database, user)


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
