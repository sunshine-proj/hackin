import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from hackin_challenges import load_challenges


@pytest.mark.parametrize("name", ["challenge.yml", "README.md", "docker-compose.yml"])
def test_missing_files_are_reported(root: Path, example: Path, name: str) -> None:
    (example / name).unlink()

    assert load_challenges(root).problems[0].message.startswith(f"{name}: file is missing")


def test_symlinked_files_are_rejected(root: Path, example: Path) -> None:
    (example / "README.md").unlink()
    (example / "README.md").symlink_to("/etc/passwd")

    assert load_challenges(root).challenges == []


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("id: [", "invalid YAML"),
        ("id: a\nid: b\n", "on line 2: duplicate key: id"),
        ("a: &x 1\nb: *x\n", "aliases are not allowed"),
        ("? [a, b]\n: c\n", "invalid YAML"),
        ("? {a: b}\n: c\n", "invalid YAML"),
        ("a: 2026-99-99\n", "invalid YAML"),
        ("!!python/object/apply:os.system ['true']\n", "invalid YAML"),
        ("", "challenge.yml: Input should be"),
        ("- just\n- a list\n", "challenge.yml: Input should be"),
    ],
)
def test_malformed_yaml_is_reported(root: Path, example: Path, text: str, message: str) -> None:
    (example / "challenge.yml").write_text(text)

    problems = load_challenges(root).problems

    assert len(problems) == 1
    assert message in problems[0].message


def test_a_flag_in_the_player_guide_is_rejected(root: Path, example: Path) -> None:
    (example / "README.md").write_text("The answer is HACKIN{second}.")

    assert "README.md: contains an expected flag" in load_challenges(root).problems[0].message


def test_duplicate_ids_reject_every_copy(root: Path, example: Path) -> None:
    shutil.copytree(example, example.parent / "copy")

    result = load_challenges(root)

    assert result.challenges == []
    assert len(result.problems) == 2


def test_one_invalid_challenge_does_not_hide_the_others(root: Path, example: Path) -> None:
    broken = Path(shutil.copytree(example, example.parent / "broken"))
    (broken / "challenge.yml").write_text("id: [")

    result = load_challenges(root)

    assert len(result.challenges) == 1
    assert len(result.problems) == 1


def test_the_command_reports_results_and_exit_status(root: Path, example: Path) -> None:
    command = [sys.executable, "-m", "hackin_challenges", str(root)]

    valid = subprocess.run(command, capture_output=True, text=True)
    (example / "README.md").unlink()
    invalid = subprocess.run(command, capture_output=True, text=True)

    assert (valid.returncode, invalid.returncode) == (0, 1)
    assert "1 valid, 0 invalid" in valid.stdout
    assert "INVALID" in invalid.stdout and "README.md" in invalid.stdout
