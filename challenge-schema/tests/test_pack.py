"""Checks the content rules of PRD section 8 for every challenge that ships."""

import re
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
