"""Instance rules: quotas, ownership, and state changes.

    starting -> running -> stopping -> stopped, failed, or expired

Requests only change the recorded state. The supervisor then makes Docker match.
Every change is conditional on the current state, so that a slow start cannot
overwrite a stop that was requested in the meantime.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from threading import Lock

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from hackin_api.models import (
    ACTIVE_STATES,
    AuditEvent,
    Challenge,
    Instance,
    InstanceState,
    Role,
    User,
    utc_now,
)

# Makes the check of the overall limit and the insert one step; see ADR 0001.
_create_lock = Lock()


@dataclass(frozen=True)
class InstanceLimits:
    max_active: int
    max_per_player: int
    labs_port: int


class InstanceConflict(Exception):
    """The action is not possible right now. The message is shown to the player."""


def record(
    database: Session, instance_id: str, action: str, outcome: str, actor: User | None = None
) -> None:
    database.add(
        AuditEvent(
            actor_id=actor.id if actor else None,
            action=action,
            instance_id=instance_id,
            outcome=outcome,
        )
    )


def start_blocker(database: Session, user: User, limits: InstanceLimits) -> str | None:
    """Return why the user cannot start a lab now, or None if they can."""
    if len(list_active(database, user)) >= limits.max_per_player:
        return "You already have as many active labs as allowed. Stop one to start another."
    active = database.scalar(
        select(func.count()).select_from(Instance).where(Instance.state.in_(ACTIVE_STATES))
    )
    if (active or 0) >= limits.max_active:
        return "All lab places are in use. Try again later."
    return None


def create(database: Session, user: User, challenge: Challenge, limits: InstanceLimits) -> Instance:
    with _create_lock:
        if any(active.challenge_id == challenge.id for active in list_active(database, user)):
            raise InstanceConflict("You already have an active lab for this challenge.")
        blocker = start_blocker(database, user, limits)
        if blocker:
            raise InstanceConflict(blocker)
        instance = Instance(
            user_id=user.id, challenge=challenge, content_version=challenge.content_version
        )
        database.add(instance)
        try:
            database.flush()
        except IntegrityError:
            database.rollback()
            raise InstanceConflict("You already have an active lab for this challenge.") from None
        record(database, instance.id, "start", "requested", user)
        database.commit()
    return instance


def list_active(database: Session, user: User) -> Sequence[Instance]:
    return database.scalars(
        select(Instance)
        .where(Instance.user_id == user.id, Instance.state.in_(ACTIVE_STATES))
        .order_by(Instance.created_at)
    ).all()


def get_for(database: Session, user: User, instance_id: str) -> Instance | None:
    """Return an instance if the user owns it or is an administrator."""
    instance = database.get(Instance, instance_id)
    if instance and (instance.user_id == user.id or user.role == Role.ADMIN):
        return instance
    return None


def _change(
    database: Session,
    instance_id: str,
    allowed: Sequence[InstanceState],
    **values: str | int | datetime | None,
) -> bool:
    """Update an instance if it is in an allowed state, and return whether it was."""
    changed = database.scalar(
        update(Instance)
        .where(Instance.id == instance_id, Instance.state.in_(allowed))
        .values(**values)
        .returning(Instance.id)
        .execution_options(synchronize_session=False)
    )
    return changed is not None


def request_stop(database: Session, user: User, instance: Instance) -> None:
    """Begin stopping. Does nothing if the instance is already stopping or over."""
    if _change(
        database,
        instance.id,
        (InstanceState.STARTING, InstanceState.RUNNING),
        state=InstanceState.STOPPING,
        final_state=InstanceState.STOPPED,
    ):
        record(database, instance.id, "stop", "requested", user)
    database.commit()
    database.refresh(instance)


def request_reset(database: Session, user: User, instance: Instance) -> None:
    """Begin recreating a running lab. It keeps its address and its end time."""
    if not _change(
        database,
        instance.id,
        (InstanceState.RUNNING,),
        state=InstanceState.STARTING,
        # The lab is rebuilt from the current definition.
        content_version=instance.challenge.content_version,
    ):
        database.rollback()
        raise InstanceConflict("Only a running lab can be reset.")
    record(database, instance.id, "reset", "requested", user)
    database.commit()
    database.refresh(instance)


def finish_start(database: Session, instance_id: str) -> bool:
    """Record a successful start. Returns False if a stop was requested meanwhile."""
    instance = database.get_one(Instance, instance_id)
    lifetime = timedelta(minutes=instance.challenge.max_lifetime_minutes)
    started = _change(
        database,
        instance_id,
        (InstanceState.STARTING,),
        state=InstanceState.RUNNING,
        expires_at=instance.expires_at or utc_now() + lifetime,
    )
    if started:
        record(database, instance_id, "start", "succeeded")
    database.commit()
    return started


def fail_start(database: Session, instance_id: str, code: str) -> None:
    """Record a failed start and have the supervisor remove any remains."""
    if _change(
        database,
        instance_id,
        (InstanceState.STARTING,),
        state=InstanceState.STOPPING,
        final_state=InstanceState.FAILED,
        error=code,
    ):
        record(database, instance_id, "start", code)
    database.commit()


def fail_running(database: Session, instance_id: str) -> None:
    """Record that a running lab no longer works, and have its remains removed."""
    if _change(
        database,
        instance_id,
        (InstanceState.RUNNING,),
        state=InstanceState.STOPPING,
        final_state=InstanceState.FAILED,
        error="lab_lost",
    ):
        record(database, instance_id, "check", "lab_lost")
    database.commit()


def finish_stop(database: Session, instance_id: str) -> None:
    instance = database.get_one(Instance, instance_id)
    final_state = instance.final_state or InstanceState.STOPPED
    if _change(
        database,
        instance_id,
        (InstanceState.STOPPING,),
        state=final_state,
        ended_at=utc_now(),
    ):
        record(database, instance_id, "remove", final_state)
    database.commit()


def expire_due(database: Session) -> None:
    """Begin stopping every running instance whose time is up."""
    expired = database.scalars(
        update(Instance)
        .where(Instance.state == InstanceState.RUNNING, Instance.expires_at <= utc_now())
        .values(state=InstanceState.STOPPING, final_state=InstanceState.EXPIRED)
        .returning(Instance.id)
        .execution_options(synchronize_session=False)
    ).all()
    for instance_id in expired:
        record(database, instance_id, "expire", "requested")
    database.commit()
