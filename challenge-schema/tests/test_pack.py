"""Checks the content rules of PRD section 8 for every challenge that ships."""

import re
import shlex
from pathlib import Path

import pytest

from hackin_challenges import FLAG, Challenge, CheckValidator, load_challenges

ROOT = Path(__file__).parents[2] / "challenges"
RESULT = load_challenges(ROOT)
MVP = {
    "beginner-linux-filesystem-001",
    "beginner-http-basics-001",
    "beginner-sql-injection-001",
    "intermediate-python-input-001",
    "intermediate-node-api-001",
}


PUBLISHED = [c for c in RESULT.challenges if c.manifest.published]
# Tests of files that say nothing about their content, such as "test -f report".
EXISTENCE = {"-e", "-f", "-d", "-s", "-r", "-w", "-x"}


def only_checks_existence(command: list[str]) -> bool:
    """Whether a check is met as soon as certain files exist, whatever the player did."""
    if re.fullmatch(r"(/\S*/)?(ba|da)?sh", command[0]) and len(command) == 3 and "c" in command[1]:
        steps = [shlex.split(step) for step in re.split(r"&&|\|\||;|\n", command[2])]
    else:
        steps = [command]
    steps = [[word for word in step if word not in ("[", "]", "test")] for step in steps if step]
    return all(
        step in (["true"], [":"]) or (len(step) == 2 and step[0] in EXISTENCE) for step in steps
    )


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        (["/bin/sh", "-c", "test -f /srv/complete"], True),
        (["/bin/sh", "-c", "[ -e /srv/a ] && test -s '/srv/b'"], True),
        (["test", "-f", "/srv/complete"], True),
        (["/bin/sh", "-c", "true"], True),
        (["/bin/sh", "-c", 'test "$(stat -c %a /srv/letter)" = 600'], False),
        (["/bin/sh", "-c", "test -f /srv/a && grep -q secret /srv/a"], False),
        (["/usr/local/bin/check", "uploads"], False),
    ],
)
def test_recognizes_checks_of_mere_existence(command: list[str], expected: bool) -> None:
    assert only_checks_existence(command) is expected


@pytest.mark.parametrize("challenge", PUBLISHED, ids=lambda c: c.manifest.id)
class TestEveryPublishedChallenge:
    """Keeps out labs without content. Challenges that are hidden may be unfinished."""

    def test_has_a_service_of_its_own(self, challenge: Challenge) -> None:
        services = challenge.compose.services.values()
        assert any(service.build for service in services), "only uses images as they are"

    def test_does_not_award_points_for_creating_files(self, challenge: Challenge) -> None:
        for validator in challenge.manifest.validation:
            if isinstance(validator, CheckValidator):
                assert not only_checks_existence(validator.command), validator.objective


def test_every_challenge_is_valid_and_the_mvp_is_complete() -> None:
    assert RESULT.problems == []
    published = {c.manifest.id for c in RESULT.challenges if c.manifest.published}
    assert published >= MVP
    assert published <= {i for path in RESULT.paths for i in path.challenges}


@pytest.mark.parametrize("challenge", RESULT.challenges, ids=lambda c: c.manifest.id)
class TestEveryChallenge:
    def test_has_enough_objectives_and_a_hint_for_each(self, challenge: Challenge) -> None:
        objectives = {objective.id for objective in challenge.manifest.objectives.items}
        assert 3 <= len(objectives) <= 5
        assert {hint.objective for hint in challenge.manifest.hints} >= objectives
        assert challenge.manifest.prerequisites

    def test_has_a_player_guide(self, challenge: Challenge) -> None:
        headings = re.findall(r"^## (.+)$", challenge.guide, re.MULTILINE)
        assert {"Scenario", "Your task", "Scope"} <= set(headings)

    def test_has_maintainer_notes_with_the_right_flags(self, challenge: Challenge) -> None:
        notes = (challenge.directory / "SOLUTION.md").read_text()
        assert "## Solution" in notes and "## Security note" in notes
        flags = FLAG.findall(notes)
        for validator in challenge.manifest.validation:
            if isinstance(validator, CheckValidator):
                assert f"`{validator.objective}`" in notes
                continue
            assert any(validator.accepts(flag) for flag in flags), validator.objective
