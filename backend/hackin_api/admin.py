"""HTTP routes for administrators: accounts, publishing, labs, and the audit log."""

from collections.abc import Sequence
from datetime import datetime
from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy import Row, select
from sqlalchemy.orm import Session

from hackin_api import users
from hackin_api.auth import CurrentUser
from hackin_api.catalog import LoadedCatalog
from hackin_api.database import Database
from hackin_api.models import ACTIVE_STATES, AuditEvent, Challenge, Instance, Role, User

RECENT_INSTANCES = 50
RECENT_EVENTS = 100


def require_admin(user: CurrentUser) -> None:
    if user.role != Role.ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only administrators can do this.")


# Every route here is for administrators only.
router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])

Password = Annotated[SecretStr, Field(max_length=256)]


class NewUser(BaseModel):
    username: Annotated[str, Field(max_length=32)]
    password: Password
    role: Role


class RoleChange(BaseModel):
    role: Role


class PasswordChange(BaseModel):
    password: Password


class AdminUser(BaseModel):
    username: str
    role: str
    created_at: datetime


class AdminChallenge(BaseModel):
    id: str
    name: str
    category: str
    difficulty: str
    content_version: int
    # Whether players can see it now, and what its manifest says.
    published: bool
    published_in_manifest: bool
    # False if its files are invalid or gone.
    available: bool


class ChallengeProblem(BaseModel):
    path: str
    message: str


class AdminCatalog(BaseModel):
    challenges: list[AdminChallenge]
    problems: list[ChallengeProblem]


class Publication(BaseModel):
    published: bool


class AdminInstance(BaseModel):
    id: str
    username: str
    challenge_id: str
    challenge_name: str
    state: str
    active: bool
    error: str | None
    created_at: datetime
    expires_at: datetime | None
    ended_at: datetime | None


class AdminEvent(BaseModel):
    id: int
    created_at: datetime
    # Null for the platform itself.
    username: str | None
    action: str
    subject: str
    outcome: str


def record(database: Session, actor: User, action: str, subject: str, outcome: str) -> None:
    database.add(AuditEvent(actor_id=actor.id, action=action, subject=subject, outcome=outcome))


def find_account(username: str, database: Database) -> User:
    user = database.scalar(select(User).where(User.username == username))
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found.")
    return user


Account = Annotated[User, Depends(find_account)]


def describe_user(user: User) -> AdminUser:
    return AdminUser(username=user.username, role=user.role, created_at=user.created_at)


@router.get("/users")
def list_users(database: Database) -> list[AdminUser]:
    return [describe_user(u) for u in database.scalars(select(User).order_by(User.username))]


@router.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(new: NewUser, actor: CurrentUser, database: Database) -> AdminUser:
    try:
        user = users.create_user(
            database, new.username, new.password.get_secret_value(), new.role, commit=False
        )
    except users.AccountError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from None
    record(database, actor, "create-user", user.username, new.role)
    database.commit()
    return describe_user(user)


@router.patch("/users/{username}")
def change_role(
    account: Account, change: RoleChange, actor: CurrentUser, database: Database
) -> AdminUser:
    if account.id == actor.id:
        # This also makes sure that an administrator always remains.
        raise HTTPException(status.HTTP_409_CONFLICT, "You cannot change your own role.")
    account.role = change.role
    record(database, actor, "change-role", account.username, change.role)
    database.commit()
    return describe_user(account)


@router.post("/users/{username}/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    account: Account, change: PasswordChange, actor: CurrentUser, database: Database
) -> None:
    """Set a password and sign the user out everywhere."""
    try:
        users.set_password(
            database, account.username, change.password.get_secret_value(), commit=False
        )
    except users.AccountError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from None
    record(database, actor, "change-password", account.username, "succeeded")
    database.commit()


def describe_challenge(challenge: Challenge) -> AdminChallenge:
    wanted = challenge.publication
    return AdminChallenge(
        id=challenge.id,
        name=challenge.name,
        category=challenge.category,
        difficulty=challenge.difficulty,
        content_version=challenge.content_version,
        published=challenge.available and (challenge.published if wanted is None else wanted),
        published_in_manifest=challenge.published,
        available=challenge.available,
    )


@router.get("/challenges")
def list_challenges(request: Request, database: Database) -> AdminCatalog:
    """Return every challenge, and the problems found when the catalog was loaded."""
    loaded: LoadedCatalog = request.app.state.catalog
    challenges = database.scalars(select(Challenge).order_by(Challenge.name))
    return AdminCatalog(
        challenges=[describe_challenge(challenge) for challenge in challenges],
        problems=[ChallengeProblem(path=str(p.path), message=p.message) for p in loaded.problems],
    )


@router.patch("/challenges/{challenge_id}")
def publish_challenge(
    challenge_id: str, change: Publication, actor: CurrentUser, database: Database
) -> AdminChallenge:
    """Show a challenge to players or hide it, whatever its manifest says."""
    challenge = database.get(Challenge, challenge_id)
    if challenge is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Challenge not found.")
    if change.published and not challenge.available:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Its files are invalid or missing, so it cannot be published."
        )
    # Follow the manifest again when the two agree.
    same = change.published == challenge.published
    challenge.publication = None if same else change.published
    outcome = "published" if change.published else "hidden"
    record(database, actor, "publish", challenge.id, outcome)
    database.commit()
    return describe_challenge(challenge)


@router.get("/instances")
def list_instances(database: Database) -> list[AdminInstance]:
    """Return all active instances, then the most recent others."""
    is_active = Instance.state.in_(ACTIVE_STATES)
    query = (
        select(Instance, User.username)
        .join(User, User.id == Instance.user_id)
        .order_by(Instance.created_at.desc())
    )
    active = database.execute(query.where(is_active)).all()
    recent = database.execute(query.where(~is_active).limit(RECENT_INSTANCES)).all()
    return describe_instances(active, True) + describe_instances(recent, False)


def describe_instances(rows: Sequence[Row[Instance, str]], active: bool) -> list[AdminInstance]:
    return [
        AdminInstance(
            id=instance.id,
            username=username,
            challenge_id=instance.challenge_id,
            challenge_name=instance.challenge.name,
            state=instance.state,
            active=active,
            error=instance.error,
            created_at=instance.created_at,
            expires_at=instance.expires_at,
            ended_at=instance.ended_at,
        )
        for instance, username in rows
    ]


@router.get("/instances/{instance_id}/logs")
def read_logs(
    instance_id: str, request: Request, actor: CurrentUser, database: Database
) -> dict[str, str]:
    """Return the last output of a lab's services, without flags."""
    if database.get(Instance, instance_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Instance not found.")
    record(database, actor, "read-logs", instance_id, "requested")
    database.commit()
    try:
        logs: dict[str, str] = request.app.state.provisioner.read_logs(instance_id)
    except httpx.HTTPError:
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY, "The lab service could not be reached."
        ) from None
    return logs


@router.get("/audit")
def list_events(database: Database) -> list[AdminEvent]:
    """Return the most recent lifecycle and administrative actions."""
    rows = database.execute(
        select(AuditEvent, User.username)
        .outerjoin(User, User.id == AuditEvent.actor_id)
        .order_by(AuditEvent.id.desc())
        .limit(RECENT_EVENTS)
    )
    return [
        AdminEvent(
            id=event.id,
            created_at=event.created_at,
            username=username,
            action=event.action,
            subject=event.subject or event.instance_id or "",
            outcome=event.outcome,
        )
        for event, username in rows
    ]
