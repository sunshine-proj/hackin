"""Levels of locked paths: a level opens once the level before it is completed.

The rule is enforced here, on the server. The browser only shows the result.
"""

from collections.abc import Iterable, Mapping
from itertools import pairwise

from sqlalchemy.orm import Session

from hackin_api import catalog, play
from hackin_api.models import Challenge, Role, User
from hackin_challenges import LearningPath


def find_blockers(
    paths: Iterable[LearningPath], visible: Mapping[str, Challenge], completed: set[str]
) -> dict[str, Challenge]:
    """Map each locked challenge to the level that has to be completed first.

    Hidden levels are skipped, so that unpublishing one does not lock the rest.
    """
    blockers: dict[str, Challenge] = {}
    for path in paths:
        if not path.locked:
            continue
        levels = [visible[i] for i in path.challenges if i in visible]
        for previous, level in pairwise(levels):
            if previous.id not in completed:
                blockers[level.id] = previous
    return blockers


def blockers_for(
    database: Session, user: User, paths: Iterable[LearningPath]
) -> dict[str, Challenge]:
    """Return the locked challenges of this user. Administrators are never locked out."""
    if user.role == Role.ADMIN:
        return {}
    visible = {challenge.id: challenge for challenge in catalog.list_published(database)}
    completed = {p.challenge_id for p in play.get_progress(database, user) if p.completed}
    return find_blockers(paths, visible, completed)
