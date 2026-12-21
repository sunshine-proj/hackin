"""Playing a challenge: flag submissions, hints, points, and progress.

Points are only ever added as rows of an append-only ledger. A unique constraint
allows one row for each objective and hint per player, so neither repeated nor
simultaneous requests can count twice.

A challenge's score is never below zero, and a player's total is the sum of these.
"""

import hashlib
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime

import structlog
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from hackin_api.catalog import Validators
from hackin_api.models import (
    Challenge,
    Hint,
    HintReveal,
    Instance,
    InstanceState,
    Objective,
    ObjectiveCompletion,
    ScoreEvent,
    Submission,
    User,
    utc_now,
)

log = structlog.get_logger(__name__)


class PlayConflict(Exception):
    """The action is not possible right now. The message is shown to the player."""


@dataclass(frozen=True)
class SubmissionResult:
    correct: bool
    points_awarded: int
    challenge_completed: bool


@dataclass(frozen=True)
class ChallengeProgress:
    challenge_id: str
    name: str
    score: int
    points: int
    objectives_completed: int
    objectives_total: int
    completed: bool


def completed_objectives(
    database: Session, user: User, challenge: Challenge
) -> dict[str, datetime]:
    rows = database.execute(
        select(ObjectiveCompletion.objective_id, ObjectiveCompletion.completed_at).where(
            ObjectiveCompletion.user_id == user.id,
            ObjectiveCompletion.challenge_id == challenge.id,
        )
    )
    return {objective_id: completed_at for objective_id, completed_at in rows}


def revealed_hints(database: Session, user: User, challenge: Challenge) -> set[str]:
    return set(
        database.scalars(
            select(HintReveal.hint_id).where(
                HintReveal.user_id == user.id, HintReveal.challenge_id == challenge.id
            )
        )
    )


def is_complete(challenge: Challenge, completed: dict[str, datetime]) -> bool:
    return all(o.id in completed for o in challenge.objectives if o.required)


def blocking_objective(
    challenge: Challenge, objective: Objective, completed: dict[str, datetime]
) -> Objective | None:
    """Return the required objective that must be completed first, if there is one."""
    if not challenge.objectives_ordered or objective.id in completed:
        return None
    for earlier in challenge.objectives:
        if earlier.id == objective.id:
            break
        if earlier.required and earlier.id not in completed:
            return earlier
    return None


def hint_cost(challenge: Challenge, hint: Hint, completed: dict[str, datetime]) -> int:
    """Return what a hint costs now. It is free once what it helps with is done."""
    if hint.objective_id is None:
        done = is_complete(challenge, completed)
    else:
        done = hint.objective_id in completed
    return 0 if done else hint.cost


def submit_flag(
    database: Session,
    user: User,
    instance: Instance,
    objective: Objective,
    flag: str,
    validators: Validators,
) -> SubmissionResult:
    """Check a flag, record the attempt, and award points the first time."""
    try:
        return _submit_flag(database, user, instance, objective, flag, validators)
    except IntegrityError:
        # A simultaneous request completed the objective first. This time that is seen.
        database.rollback()
        return _submit_flag(database, user, instance, objective, flag, validators)


def _submit_flag(
    database: Session,
    user: User,
    instance: Instance,
    objective: Objective,
    flag: str,
    validators: Validators,
) -> SubmissionResult:
    challenge = instance.challenge
    is_running = database.scalar(
        select(Instance.id).where(
            Instance.id == instance.id,
            Instance.state == InstanceState.RUNNING,
            Instance.expires_at > utc_now(),
        )
    )
    if is_running is None:
        raise PlayConflict("The lab must be running to submit a flag.")
    if instance.content_version != challenge.content_version:
        raise PlayConflict("This challenge has been updated. Reset the lab and try again.")
    validator = validators.get((challenge.id, objective.id))
    if validator is None:
        raise PlayConflict("This objective cannot be completed right now.")
    completed = completed_objectives(database, user, challenge)
    blocker = blocking_objective(challenge, objective, completed)
    if blocker:
        raise PlayConflict(f"Complete “{blocker.title}” first.")

    correct = validator.accepts(flag)
    database.add(
        Submission(
            user_id=user.id,
            instance_id=instance.id,
            objective_id=objective.id,
            flag_hash=hashlib.sha256(flag.encode()).hexdigest(),
            correct=correct,
        )
    )
    points = 0
    if correct and objective.id not in completed:
        points = objective.points
        completion = ObjectiveCompletion(
            user_id=user.id, challenge_id=challenge.id, objective_id=objective.id
        )
        database.add(completion)
        _add_points(database, user, challenge, "objective", objective.id, points)
        completed[objective.id] = utc_now()
    result = SubmissionResult(correct, points, is_complete(challenge, completed))
    # The attempt, the completion, and the points are saved together or not at all.
    database.commit()
    log.info(
        "submission_checked",
        user_id=str(user.id),
        instance=instance.id,
        objective=objective.id,
        correct=correct,
        points=points,
    )
    return result


def reveal_hint(database: Session, user: User, challenge: Challenge, hint: Hint) -> None:
    """Reveal a hint, charging for it the first time."""
    if hint.id in revealed_hints(database, user, challenge):
        return
    cost = hint_cost(challenge, hint, completed_objectives(database, user, challenge))
    database.add(HintReveal(user_id=user.id, challenge_id=challenge.id, hint_id=hint.id))
    if cost:
        _add_points(database, user, challenge, "hint", hint.id, -cost)
    try:
        database.commit()
    except IntegrityError:
        # A simultaneous request has already revealed it and been charged.
        database.rollback()


def _add_points(
    database: Session, user: User, challenge: Challenge, source: str, source_id: str, points: int
) -> None:
    database.add(
        ScoreEvent(
            user_id=user.id,
            challenge_id=challenge.id,
            source=source,
            source_id=source_id,
            points=points,
        )
    )


def get_progress(database: Session, user: User) -> list[ChallengeProgress]:
    """Return the player's progress in every challenge they have begun."""
    sums = database.execute(
        select(ScoreEvent.challenge_id, func.sum(ScoreEvent.points))
        .where(ScoreEvent.user_id == user.id)
        .group_by(ScoreEvent.challenge_id)
    )
    scores = {challenge_id: int(points) for challenge_id, points in sums}
    completed: dict[str, dict[str, datetime]] = defaultdict(dict)
    for row in database.scalars(
        select(ObjectiveCompletion).where(ObjectiveCompletion.user_id == user.id)
    ):
        completed[row.challenge_id][row.objective_id] = row.completed_at
    challenges = database.scalars(
        select(Challenge)
        .where(Challenge.id.in_(scores.keys() | completed.keys()))
        .options(selectinload(Challenge.objectives))
        .order_by(Challenge.name)
    )
    return [
        ChallengeProgress(
            challenge_id=challenge.id,
            name=challenge.name,
            score=max(0, scores.get(challenge.id, 0)),
            points=challenge.points,
            objectives_completed=sum(o.id in completed[challenge.id] for o in challenge.objectives),
            objectives_total=len(challenge.objectives),
            completed=is_complete(challenge, completed[challenge.id]),
        )
        for challenge in challenges
    ]
