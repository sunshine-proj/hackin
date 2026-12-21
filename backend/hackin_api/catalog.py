"""Copy validated challenge definitions into the database, and read them back."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

import structlog
from sqlalchemy import ColumnElement, and_, case, func, select, update
from sqlalchemy.orm import Session, selectinload

from hackin_api.models import Challenge, Hint, Objective, Role, User
from hackin_challenges import Challenge as Definition
from hackin_challenges import CheckValidator, FlagValidator, LearningPath, Problem, load_challenges

# Validators by challenge and objective ID. Kept in memory only, because they are private.
Validators = dict[tuple[str, str], FlagValidator | CheckValidator]


@dataclass(frozen=True)
class LoadedCatalog:
    """What is kept in memory from the challenge directory."""

    validators: Validators = field(default_factory=dict)
    paths: list[LearningPath] = field(default_factory=list)
    problems: list[Problem] = field(default_factory=list)


log = structlog.get_logger(__name__)


def sync_catalog(database: Session, directory: Path) -> LoadedCatalog:
    """Make the database match the challenge directory, and return the rest.

    Challenges that are invalid or gone are hidden rather than deleted, because
    player progress will refer to them.
    """
    result = load_challenges(directory)
    for problem in result.problems:
        log.error("invalid_challenge", path=str(problem.path), problem=problem.message)
    for definition in result.challenges:
        database.merge(to_model(definition))
    valid_ids = [definition.manifest.id for definition in result.challenges]
    database.execute(
        update(Challenge).where(Challenge.id.not_in(valid_ids)).values(available=False)
    )
    database.commit()
    log.info("catalog_loaded", valid=len(result.challenges), invalid=len(result.problems))
    validators = {
        (definition.manifest.id, validator.objective): validator
        for definition in result.challenges
        for validator in definition.manifest.validation
    }
    return LoadedCatalog(validators, result.paths, result.problems)


def to_model(definition: Definition) -> Challenge:
    manifest = definition.manifest
    return Challenge(
        id=manifest.id,
        schema_version=manifest.schema_version,
        content_version=manifest.content_version,
        available=True,
        published=manifest.published,
        name=manifest.name,
        category=manifest.category,
        tags=manifest.tags,
        difficulty=manifest.difficulty,
        description=manifest.description,
        learning_objectives=manifest.learning_objectives,
        prerequisites=manifest.prerequisites,
        points=manifest.points,
        estimated_minutes=manifest.estimated_minutes,
        access=manifest.access,
        max_lifetime_minutes=manifest.lifecycle.max_lifetime_minutes,
        objectives_ordered=manifest.objectives.ordered,
        guide=definition.guide,
        objectives=[
            Objective(
                challenge_id=manifest.id,
                id=objective.id,
                position=position,
                type=objective.type,
                title=objective.title,
                description=objective.description,
                points=objective.points,
                required=objective.required,
            )
            for position, objective in enumerate(manifest.objectives.items)
        ],
        hints=[
            Hint(
                challenge_id=manifest.id,
                id=hint.id,
                position=position,
                objective_id=hint.objective,
                text=hint.text,
                cost=hint.cost,
            )
            for position, hint in enumerate(manifest.hints)
        ],
    )


def is_visible() -> ColumnElement[bool]:
    """Select challenges that players may see."""
    return and_(
        Challenge.available, func.coalesce(Challenge.publication, Challenge.published).is_(True)
    )


def list_published(database: Session) -> Sequence[Challenge]:
    """Return published challenges, easiest first."""
    difficulty = case({"beginner": 0, "intermediate": 1, "advanced": 2}, value=Challenge.difficulty)
    return database.scalars(
        select(Challenge)
        .where(is_visible())
        .order_by(difficulty, Challenge.category, Challenge.name, Challenge.id)
    ).all()


def get_challenge(database: Session, user: User, challenge_id: str) -> Challenge | None:
    """Return a challenge that the user may see. Administrators can preview hidden ones."""
    visible = Challenge.available if user.role == Role.ADMIN else is_visible()
    return database.scalar(
        select(Challenge)
        .where(visible, Challenge.id == challenge_id)
        .options(selectinload(Challenge.objectives), selectinload(Challenge.hints))
    )
