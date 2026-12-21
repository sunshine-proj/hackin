"""Database models. Private validation data is deliberately not stored here."""

import secrets
import uuid
from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    LargeBinary,
    MetaData,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utc_now() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_label)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "pk": "pk_%(table_name)s",
        }
    )


class Role(StrEnum):
    PLAYER = "player"
    ADMIN = "admin"


class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('player', 'admin')", name="role"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(String(32), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class UserSession(Base):
    """A signed-in browser. Only a hash of its token is stored."""

    __tablename__ = "sessions"

    token_hash: Mapped[bytes] = mapped_column(LargeBinary(32), primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    user: Mapped[User] = relationship(lazy="joined", innerjoin=True)


class Challenge(Base):
    __tablename__ = "challenges"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    schema_version: Mapped[int]
    content_version: Mapped[int]
    # False if the challenge's files are invalid or gone.
    available: Mapped[bool]
    # What the manifest says, unless an administrator decided otherwise below.
    published: Mapped[bool]
    publication: Mapped[bool | None]
    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(64))
    tags: Mapped[list[str]] = mapped_column(JSON)
    difficulty: Mapped[str] = mapped_column(String(16))
    description: Mapped[str] = mapped_column(Text)
    learning_objectives: Mapped[list[str]] = mapped_column(JSON)
    prerequisites: Mapped[list[str]] = mapped_column(JSON)
    points: Mapped[int]
    estimated_minutes: Mapped[int]
    max_lifetime_minutes: Mapped[int]
    # How players reach the lab: "http" or "terminal".
    access: Mapped[str] = mapped_column(String(16))
    objectives_ordered: Mapped[bool]
    guide: Mapped[str] = mapped_column(Text)

    objectives: Mapped[list["Objective"]] = relationship(
        cascade="all, delete-orphan", order_by="Objective.position"
    )
    hints: Mapped[list["Hint"]] = relationship(
        cascade="all, delete-orphan", order_by="Hint.position"
    )


class Objective(Base):
    __tablename__ = "objectives"

    challenge_id: Mapped[str] = mapped_column(
        ForeignKey("challenges.id", ondelete="CASCADE"), primary_key=True
    )
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    position: Mapped[int]
    type: Mapped[str] = mapped_column(String(16))
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    points: Mapped[int]
    required: Mapped[bool]


class Hint(Base):
    __tablename__ = "hints"

    challenge_id: Mapped[str] = mapped_column(
        ForeignKey("challenges.id", ondelete="CASCADE"), primary_key=True
    )
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    position: Mapped[int]
    objective_id: Mapped[str | None] = mapped_column(String(64))
    text: Mapped[str] = mapped_column(Text)
    cost: Mapped[int]


class InstanceState(StrEnum):
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    STOPPED = "stopped"
    FAILED = "failed"
    EXPIRED = "expired"


# Instances in these states may still have Docker resources.
ACTIVE_STATES = (InstanceState.STARTING, InstanceState.RUNNING, InstanceState.STOPPING)
_IS_ACTIVE = text("state IN ('starting', 'running', 'stopping')")


class Instance(Base):
    """One player's copy of a challenge lab. Rows are kept after the lab is gone."""

    __tablename__ = "instances"
    __table_args__ = (
        # Allows one active instance per player and challenge, even for simultaneous requests.
        Index(
            "uq_instances_active_challenge",
            "user_id",
            "challenge_id",
            unique=True,
            postgresql_where=_IS_ACTIVE,
            sqlite_where=_IS_ACTIVE,
        ),
        Index("ix_instances_state", "state"),
    )

    id: Mapped[str] = mapped_column(
        String(16), primary_key=True, default=lambda: secrets.token_hex(8)
    )
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), index=True)
    challenge_id: Mapped[str] = mapped_column(ForeignKey("challenges.id"))
    content_version: Mapped[int]
    state: Mapped[str] = mapped_column(String(16), default=InstanceState.STARTING)
    # The state to enter once a stopping instance's resources are gone.
    final_state: Mapped[str | None] = mapped_column(String(16))
    error: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    challenge: Mapped[Challenge] = relationship(lazy="joined", innerjoin=True)


class AuditEvent(Base):
    """Append-only record of actions. The actor is null for the platform itself."""

    __tablename__ = "audit_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    actor_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(32))
    instance_id: Mapped[str | None] = mapped_column(ForeignKey("instances.id"), index=True)
    # What an administrative action was about, such as a user name.
    subject: Mapped[str | None] = mapped_column(String(64))
    outcome: Mapped[str] = mapped_column(String(64))


class ObjectiveCompletion(Base):
    """A player's completed objective.

    Objective and hint IDs are not foreign keys in the tables below, so that updating
    a challenge can never remove or block a player's history.
    """

    __tablename__ = "objective_completions"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), primary_key=True)
    challenge_id: Mapped[str] = mapped_column(ForeignKey("challenges.id"), primary_key=True)
    objective_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class HintReveal(Base):
    __tablename__ = "hint_reveals"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), primary_key=True)
    challenge_id: Mapped[str] = mapped_column(ForeignKey("challenges.id"), primary_key=True)
    hint_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    revealed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class ScoreEvent(Base):
    """Append-only ledger of points. Each objective and hint counts once per player."""

    __tablename__ = "score_events"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "challenge_id", "source", "source_id", name="uq_score_events_source"
        ),
        CheckConstraint("source IN ('objective', 'hint')", name="source"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    challenge_id: Mapped[str] = mapped_column(ForeignKey("challenges.id"))
    source: Mapped[str] = mapped_column(String(16))
    source_id: Mapped[str] = mapped_column(String(64))
    points: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class Submission(Base):
    """An attempt to complete an objective. Only a hash of the flag is kept."""

    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), index=True)
    instance_id: Mapped[str] = mapped_column(ForeignKey("instances.id"), index=True)
    objective_id: Mapped[str] = mapped_column(String(64))
    # Null for objectives that are checked by a command.
    flag_hash: Mapped[str | None] = mapped_column(String(64))
    correct: Mapped[bool]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
