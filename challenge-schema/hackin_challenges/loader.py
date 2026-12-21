"""Load challenge directories, reporting invalid ones instead of failing."""

import re
from collections import Counter
from collections.abc import Hashable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from hackin_challenges.compose import ComposeFile, check_build_contexts, check_no_interpolation
from hackin_challenges.manifest import FlagValidator, Manifest
from hackin_challenges.paths import LearningPath, PathsFile

MAX_FILE_BYTES = 256 * 1024
FLAG = re.compile(r"HACKIN\{[^{}\s]+\}")


class ChallengeError(Exception):
    """A challenge is invalid. The message is safe to show to its author."""


@dataclass(frozen=True)
class Challenge:
    directory: Path
    manifest: Manifest
    compose: ComposeFile
    guide: str


@dataclass(frozen=True)
class Problem:
    path: Path
    message: str


@dataclass(frozen=True)
class LoadResult:
    challenges: list[Challenge]
    problems: list[Problem]
    paths: list[LearningPath] = field(default_factory=list)


class StrictLoader(yaml.SafeLoader):
    """A safe loader that rejects duplicate keys and aliases."""

    def compose_node(self, parent: yaml.Node | None, index: int) -> yaml.Node | None:
        if self.check_event(yaml.AliasEvent):
            raise yaml.constructor.ConstructorError(
                None, None, "aliases are not allowed", self.current_event_mark()
            )
        return super().compose_node(parent, index)

    def current_event_mark(self) -> Any:  # noqa: ANN401 - PyYAML is partly untyped
        return self.peek_event().start_mark  # type: ignore[no-untyped-call]

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict[Hashable, Any]:
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=True)
            if key in seen:
                raise yaml.constructor.ConstructorError(
                    None, None, f"duplicate key: {key}", key_node.start_mark
                )
            seen.add(key)
        return super().construct_mapping(node, deep)


def load_challenges(root: Path) -> LoadResult:
    """Load every <difficulty>/<directory>/challenge.yml below root, and paths.yml."""
    challenges: list[Challenge] = []
    problems: list[Problem] = []
    for directory in sorted(path for path in root.glob("*/*") if path.is_dir()):
        try:
            challenges.append(load_challenge(directory))
        except ChallengeError as error:
            problems.append(Problem(directory.relative_to(root), str(error)))

    counts = Counter(challenge.manifest.id for challenge in challenges)
    unique = []
    for challenge in challenges:
        if counts[challenge.manifest.id] == 1:
            unique.append(challenge)
        else:
            message = f"challenge.yml: id {challenge.manifest.id} is used more than once"
            problems.append(Problem(challenge.directory.relative_to(root), message))
    paths = []
    if (root / "paths.yml").exists():
        try:
            paths = load_paths(root, {challenge.manifest.id for challenge in unique})
        except ChallengeError as error:
            problems.append(Problem(Path("paths.yml"), str(error)))
    return LoadResult(unique, problems, paths)


def load_paths(root: Path, known_ids: set[str]) -> list[LearningPath]:
    try:
        file = PathsFile.model_validate(parse_yaml("paths.yml", read_file(root, "paths.yml")))
    except ValidationError as error:
        raise ChallengeError(describe("paths.yml", error)) from None
    found = file.problems(known_ids)
    if found:
        raise ChallengeError("\n".join(f"paths.yml: {problem}" for problem in found))
    return file.paths


def load_challenge(directory: Path) -> Challenge:
    manifest_text = read_file(directory, "challenge.yml")
    guide = read_file(directory, "README.md")
    compose_text = read_file(directory, "docker-compose.yml")

    try:
        manifest = Manifest.model_validate(parse_yaml("challenge.yml", manifest_text))
    except ValidationError as error:
        raise ChallengeError(describe("challenge.yml", error)) from None
    try:
        data = parse_yaml("docker-compose.yml", compose_text)
        check_no_interpolation(data)
        compose = ComposeFile.model_validate(data)
        check_build_contexts(compose, directory)
    except ValidationError as error:
        raise ChallengeError(describe("docker-compose.yml", error)) from None
    except ValueError as error:
        raise ChallengeError(f"docker-compose.yml: {error}") from None

    if directory.parent.name != manifest.difficulty:
        raise ChallengeError(
            f"challenge.yml: a {manifest.difficulty} challenge must be in {manifest.difficulty}/"
        )
    if {service.name for service in manifest.services} != set(compose.services):
        raise ChallengeError("challenge.yml: services must match those in docker-compose.yml")

    flags = [v for v in manifest.validation if isinstance(v, FlagValidator)]
    for name, text in (("challenge.yml", manifest_text), ("README.md", guide)):
        if any(v.accepts(flag) for flag in FLAG.findall(text) for v in flags):
            raise ChallengeError(f"{name}: contains an expected flag")
    return Challenge(directory, manifest, compose, guide)


def read_file(directory: Path, name: str) -> str:
    path = directory / name
    if path.is_symlink() or not path.is_file():
        raise ChallengeError(f"{name}: file is missing or is a symbolic link")
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ChallengeError(f"{name}: file is larger than {MAX_FILE_BYTES // 1024} KiB")
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise ChallengeError(f"{name}: file is not valid UTF-8") from None


def parse_yaml(name: str, text: str) -> Any:  # noqa: ANN401 - validated by the caller
    try:
        return yaml.load(text, Loader=StrictLoader)  # noqa: S506 - extends SafeLoader
    except yaml.MarkedYAMLError as error:
        line = f" on line {error.problem_mark.line + 1}" if error.problem_mark else ""
        raise ChallengeError(f"{name}: invalid YAML{line}: {error.problem}") from None
    except (yaml.YAMLError, TypeError, ValueError, RecursionError):
        raise ChallengeError(f"{name}: invalid YAML") from None


def describe(name: str, error: ValidationError) -> str:
    """List validation errors by location, without repeating the rejected values."""
    lines = []
    for item in error.errors(include_url=False, include_input=False):
        location = ".".join(str(part) for part in item["loc"])
        lines.append(f"{name}: {location + ': ' if location else ''}{item['msg']}")
    return "\n".join(lines)
