import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml

FIXTURES = Path(__file__).parent / "fixtures" / "challenges"

EditYaml = Callable[[str, Callable[[Any], object]], None]


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """A writable copy of the example challenge tree."""
    return Path(shutil.copytree(FIXTURES, tmp_path / "challenges"))


@pytest.fixture
def example(root: Path) -> Path:
    return root / "beginner" / "example"


@pytest.fixture
def edit(example: Path) -> EditYaml:
    """Change a YAML file of the example challenge in place."""

    def apply(name: str, change: Callable[[Any], object]) -> None:
        data = yaml.safe_load((example / name).read_text())
        change(data)
        (example / name).write_text(yaml.safe_dump(data))

    return apply
