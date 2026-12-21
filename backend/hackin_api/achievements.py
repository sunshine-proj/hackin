"""Titles, streaks, and badges.

Everything here is calculated from recorded progress and nothing is stored, so the
rules can change without a migration and can never disagree with the history.
"""

from collections.abc import Collection, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from hackin_api.catalog import is_visible
from hackin_api.models import Challenge, ObjectiveCompletion, ScoreEvent, User, utc_now
from hackin_api.play import get_progress

TITLES = (
    (0, "Newcomer"),
    (50, "Explorer"),
    (200, "Investigator"),
    (400, "Specialist"),
    (750, "Expert"),
)


@dataclass(frozen=True)
class Badge:
    id: str
    name: str
    description: str
    earned: bool


@dataclass(frozen=True)
class Achievements:
    title: str
    # The next title and the points still needed for it, or null at the top.
    next_title: str | None
    points_to_next: int | None
    current_streak: int
    longest_streak: int
    badges: list[Badge]


def get_title(total: int) -> str:
    return next(name for points, name in reversed(TITLES) if total >= points)


def get_streaks(days: Collection[date], today: date) -> tuple[int, int]:
    """Return the current and the longest run of consecutive days.

    The current streak is still alive if the last day was yesterday.
    """
    longest = run = 0
    previous: date | None = None
    for day in sorted(set(days)):
        run = run + 1 if previous == day - timedelta(days=1) else 1
        longest = max(longest, run)
        previous = day
    alive = previous is not None and previous >= today - timedelta(days=1)
    return (run if alive else 0), longest


def to_day(moment: datetime) -> date:
    # SQLite, used in tests, returns times without a zone. They are always UTC.
    return (moment if moment.tzinfo else moment.replace(tzinfo=UTC)).astimezone(UTC).date()


def get_achievements(database: Session, user: User) -> Achievements:
    progress = get_progress(database, user)
    total = sum(item.score for item in progress)
    completed = {item.challenge_id for item in progress if item.completed}
    completions = database.scalars(
        select(ObjectiveCompletion).where(ObjectiveCompletion.user_id == user.id)
    ).all()
    paid_hints = set(
        database.scalars(
            select(ScoreEvent.challenge_id).where(
                ScoreEvent.user_id == user.id, ScoreEvent.source == "hint"
            )
        )
    )
    challenges = database.scalars(
        select(Challenge).where(is_visible()).options(selectinload(Challenge.objectives))
    ).all()
    current, longest = get_streaks([to_day(c.completed_at) for c in completions], to_day(utc_now()))
    upcoming = next(((points, name) for points, name in TITLES if points > total), None)
    return Achievements(
        title=get_title(total),
        next_title=upcoming[1] if upcoming else None,
        points_to_next=upcoming[0] - total if upcoming else None,
        current_streak=current,
        longest_streak=longest,
        badges=get_badges(
            challenges,
            {(c.challenge_id, c.objective_id) for c in completions},
            completed,
            paid_hints,
            longest,
        ),
    )


def get_badges(
    challenges: Sequence[Challenge],
    objectives: set[tuple[str, str]],
    completed: set[str],
    paid_hints: set[str],
    longest_streak: int,
) -> list[Badge]:
    optional = {(c.id, o.id) for c in challenges for o in c.objectives if not o.required}
    categories = {c.category for c in challenges if c.id in completed}
    visible = {c.id for c in challenges}
    return [
        Badge("first-objective", "First find", "Complete an objective.", bool(objectives)),
        Badge("first-challenge", "Case closed", "Complete a challenge.", bool(completed)),
        Badge(
            "unaided",
            "Unaided",
            "Complete a challenge without paying for a hint.",
            bool(completed - paid_hints),
        ),
        Badge(
            "extra-mile", "Extra mile", "Complete a bonus objective.", bool(objectives & optional)
        ),
        Badge(
            "all-rounder",
            "All-rounder",
            "Complete challenges in three categories.",
            len(categories) >= 3,
        ),
        Badge(
            "on-a-roll",
            "On a roll",
            "Complete objectives on three days in a row.",
            longest_streak >= 3,
        ),
        Badge(
            "completionist",
            "Completionist",
            "Complete every challenge.",
            bool(visible) and visible <= completed,
        ),
    ]
