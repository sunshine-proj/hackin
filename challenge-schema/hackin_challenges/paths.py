"""Learning paths: ordered lists of challenges, defined in challenges/paths.yml.

A locked path is a game of levels: each challenge opens only after the one
before it is completed. The platform enforces this on the server.
"""

from typing import Annotated, Literal

from pydantic import Field

from hackin_challenges.manifest import Line, Slug, StrictModel, Text


class LearningPath(StrictModel):
    id: Slug
    name: Line
    description: Text
    challenges: Annotated[list[Slug], Field(min_length=1, max_length=50)]
    locked: bool = False


class PathsFile(StrictModel):
    schema_version: Literal[1]
    paths: Annotated[list[LearningPath], Field(max_length=50)]

    def problems(self, known_ids: set[str]) -> list[str]:
        """Describe every path that cannot be used."""
        ids = [path.id for path in self.paths]
        found = [
            f"path {i} is defined more than once" for i in sorted(set(ids)) if ids.count(i) > 1
        ]
        for path in self.paths:
            unknown = sorted(set(path.challenges) - known_ids)
            if unknown:
                found.append(f"path {path.id} has unknown challenges: {', '.join(unknown)}")
            if len(set(path.challenges)) != len(path.challenges):
                found.append(f"path {path.id} lists a challenge more than once")
        in_locked = [i for path in self.paths if path.locked for i in set(path.challenges)]
        found += [
            f"challenge {i} is a level of more than one locked path"
            for i in sorted(set(in_locked))
            if in_locked.count(i) > 1
        ]
        return found
