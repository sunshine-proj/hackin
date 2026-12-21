from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from conftest import EditYaml

from hackin_challenges import load_challenges


def test_the_example_is_valid(root: Path) -> None:
    result = load_challenges(root)

    assert result.problems == []
    assert [challenge.manifest.id for challenge in result.challenges] == ["beginner-example-001"]


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda m: m.pop("name"), "name: Field required"),
        (lambda m: m.update(extra=1), "extra: Extra inputs are not permitted"),
        (lambda m: m.update(schema_version=2), "schema_version"),
        (lambda m: m.update(id="Not A Slug"), "id: String should match"),
        (lambda m: m.update(published="yes"), "published: Input should be a valid boolean"),
        (lambda m: m.update(points=99), "objectives add up to 100"),
        (lambda m: m.update(difficulty="advanced"), "must be in advanced/"),
        (lambda m: m["services"].pop(), "services must match"),
        (lambda m: m["services"][0].update(expose={"protocol": "ssh"}), "expose"),
        (lambda m: m["services"][0].update(expose={"protocol": "terminal"}), "command"),
        (lambda m: m["services"][0].pop("expose"), "exactly one service must have expose"),
        (lambda m: m["objectives"]["items"][1].update(id="find-header"), "duplicate objective IDs"),
        (lambda m: m["hints"][0].update(objective="nope"), "unknown objective nope"),
        (lambda m: m["hints"][0].update(cost=101), "hints cost more"),
        (lambda m: m["validation"].pop(), "exactly one entry for each objective"),
        (lambda m: m["validation"][0].update(sha256="HACKIN{example}"), "validation.0.flag.sha256"),
        (lambda m: m["deployment"].update(compose_file="../x.yml"), "compose_file"),
        (lambda m: m.update(description="Try HACKIN{example}"), "contains an expected flag"),
    ],
)
def test_invalid_manifests_are_reported(
    root: Path, edit: EditYaml, change: Callable[[Any], object], message: str
) -> None:
    edit("challenge.yml", change)

    result = load_challenges(root)

    assert result.challenges == []
    assert message in result.problems[0].message


def test_a_service_can_offer_a_terminal(root: Path, edit: EditYaml) -> None:
    expose = {"protocol": "terminal", "command": ["/bin/bash", "-l"]}
    edit("challenge.yml", lambda m: m["services"][0].update(expose=expose))

    [challenge] = load_challenges(root).challenges
    assert challenge.manifest.exposed_service.name == "web"


def as_check(manifest: Any) -> None:  # noqa: ANN401
    """Turn the second objective into one that is checked by a command."""
    manifest["objectives"]["items"][1]["type"] = "check"
    manifest["validation"][1] = {
        "objective": "find-page",
        "type": "check",
        "service": "web",
        "command": ["test", "-e", "/tmp/done"],
    }


def test_objectives_can_be_checked_by_a_command(root: Path, edit: EditYaml) -> None:
    edit("challenge.yml", as_check)

    assert load_challenges(root).problems == []


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda m: m["validation"][1].update(service="nope"), "unknown service nope"),
        (lambda m: m["validation"][1].update(command=[]), "command"),
        (lambda m: m["objectives"]["items"][1].update(type="flag"), "does not match"),
        (lambda m: m.update(tags=["a", "a"]), "duplicate tags: a"),
    ],
)
def test_invalid_checks_and_tags_are_reported(
    root: Path, edit: EditYaml, change: Callable[[Any], object], message: str
) -> None:
    edit("challenge.yml", as_check)
    edit("challenge.yml", change)

    assert message in load_challenges(root).problems[0].message


def test_errors_do_not_repeat_a_rejected_flag(root: Path, edit: EditYaml) -> None:
    edit("challenge.yml", lambda m: m["validation"][0].update(sha256="HACKIN{example}"))

    assert "HACKIN{" not in load_challenges(root).problems[0].message
