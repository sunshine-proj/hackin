import shutil
from pathlib import Path

import pytest

from hackin_challenges import Challenge
from hackin_challenges.loader import load_challenge

EXAMPLE = Path(__file__).parents[2] / "challenge-schema/tests/fixtures/challenges/beginner/example"


@pytest.fixture
def example_directory(tmp_path: Path) -> Path:
    """A writable copy of a challenge with a web service that depends on a database."""
    return Path(shutil.copytree(EXAMPLE, tmp_path / "beginner" / "example"))


@pytest.fixture
def example(example_directory: Path) -> Challenge:
    return load_challenge(example_directory)


@pytest.fixture
def routes_directory(tmp_path: Path) -> Path:
    path = tmp_path / "routes"
    path.mkdir()
    return path
