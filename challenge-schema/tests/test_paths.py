from pathlib import Path

import pytest

from hackin_challenges import load_challenges

HEAD = "schema_version: 1\npaths:\n"
ENTRY = "  - {{id: {}, name: A path, description: Text, challenges: [{}]}}\n"
LOCKED = "  - {{id: {}, name: A game, description: Text, locked: true, challenges: [{}]}}\n"
ID = "beginner-example-001"


def test_paths_are_loaded(root: Path) -> None:
    (root / "paths.yml").write_text(HEAD + ENTRY.format("one", ID))

    result = load_challenges(root)

    assert result.problems == []
    assert [path.challenges for path in result.paths] == [[ID]]


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (HEAD + ENTRY.format("one", "nope"), "unknown challenges: nope"),
        (HEAD + ENTRY.format("one", f"{ID}, {ID}"), "more than once"),
        (HEAD + ENTRY.format("one", ID) * 2, "one is defined more than once"),
        (HEAD + ENTRY.format("one", ""), "challenges"),
        (
            HEAD + LOCKED.format("a", ID) + LOCKED.format("b", ID),
            f"{ID} is a level of more than one locked path",
        ),
        (HEAD + "  - {id: a, name: A, description: T, locked: 1, challenges: [x]}\n", "locked"),
        ("schema_version: 2\npaths: []\n", "schema_version"),
        ("paths: [", "invalid YAML"),
    ],
)
def test_invalid_paths_are_reported_without_hiding_challenges(
    root: Path, text: str, message: str
) -> None:
    (root / "paths.yml").write_text(text)

    result = load_challenges(root)

    assert result.paths == []
    assert len(result.challenges) == 1
    assert message in result.problems[0].message


def test_paths_are_unlocked_unless_marked(root: Path) -> None:
    (root / "paths.yml").write_text(HEAD + ENTRY.format("open", ID) + LOCKED.format("game", ID))

    result = load_challenges(root)

    assert result.problems == []
    assert [path.locked for path in result.paths] == [False, True]
