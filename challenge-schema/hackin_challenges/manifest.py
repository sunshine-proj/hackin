"""Schema version 1 of challenge.yml."""

import hashlib
import hmac
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Slug = Annotated[str, StringConstraints(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$", max_length=64)]
Line = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
Sha256 = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
Points = Annotated[int, Field(ge=1, le=1000)]


class StrictModel(BaseModel):
    """Reject unknown keys and implicit type conversions."""

    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)


class HttpExposure(StrictModel):
    """The one port of a service that players may reach through the proxy."""

    protocol: Literal["http"]
    port: Annotated[int, Field(ge=1, le=65535)]


class TerminalExposure(StrictModel):
    """A command that players use in a browser terminal, running inside the service."""

    protocol: Literal["terminal"]
    command: Annotated[list[Line], Field(min_length=1, max_length=8)]


class Service(StrictModel):
    name: Slug
    expose: Annotated[HttpExposure | TerminalExposure, Field(discriminator="protocol")] | None = (
        None
    )


class Objective(StrictModel):
    id: Slug
    type: Literal["flag", "check"]
    title: Line
    description: Text
    points: Points
    required: bool = True


class Objectives(StrictModel):
    ordered: bool
    items: Annotated[list[Objective], Field(min_length=1, max_length=20)]


class Hint(StrictModel):
    id: Slug
    objective: Slug | None = None
    text: Text
    cost: Annotated[int, Field(ge=0, le=1000)]


class Deployment(StrictModel):
    compose_file: Literal["docker-compose.yml"]
    startup_timeout_seconds: Annotated[int, Field(ge=5, le=300)]


class Lifecycle(StrictModel):
    max_lifetime_minutes: Annotated[int, Field(ge=5, le=480)]


class FlagValidator(StrictModel):
    """Private. Holds a hash because the flag itself must not be in the manifest."""

    objective: Slug
    type: Literal["flag"]
    sha256: Sha256

    def accepts(self, submission: str) -> bool:
        digest = hashlib.sha256(submission.encode()).hexdigest()
        return hmac.compare_digest(digest, self.sha256)


class CheckValidator(StrictModel):
    """A command that inspects a running lab. It succeeds if the objective is met."""

    objective: Slug
    type: Literal["check"]
    service: Slug
    command: Annotated[list[Line], Field(min_length=1, max_length=8)]


Validator = Annotated[FlagValidator | CheckValidator, Field(discriminator="type")]


class Manifest(StrictModel):
    schema_version: Literal[1]
    id: Slug
    content_version: Annotated[int, Field(ge=1)]
    published: bool
    name: Line
    category: Slug
    tags: Annotated[list[Slug], Field(max_length=10)] = Field(default_factory=list)
    difficulty: Literal["beginner", "intermediate", "advanced"]
    description: Text
    learning_objectives: Annotated[list[Line], Field(min_length=1, max_length=10)]
    prerequisites: Annotated[list[Line], Field(max_length=10)]
    points: Annotated[int, Field(ge=1)]
    estimated_minutes: Annotated[int, Field(ge=1, le=600)]
    services: Annotated[list[Service], Field(min_length=1, max_length=6)]
    objectives: Objectives
    hints: Annotated[list[Hint], Field(max_length=20)]
    deployment: Deployment
    lifecycle: Lifecycle
    validation: list[Validator]

    @property
    def exposed_service(self) -> Service:
        return next(service for service in self.services if service.expose is not None)

    @property
    def access(self) -> Literal["http", "terminal"]:
        """How players reach the lab."""
        expose = self.exposed_service.expose
        return "terminal" if isinstance(expose, TerminalExposure) else "http"

    @model_validator(mode="after")
    def check_references(self) -> Self:
        objective_ids = [objective.id for objective in self.objectives.items]
        validated_ids = [validator.objective for validator in self.validation]
        for label, ids in (
            ("service names", [service.name for service in self.services]),
            ("objective IDs", objective_ids),
            ("hint IDs", [hint.id for hint in self.hints]),
            ("validation objectives", validated_ids),
            ("tags", self.tags),
        ):
            duplicates = sorted({item for item in ids if ids.count(item) > 1})
            if duplicates:
                raise ValueError(f"duplicate {label}: {', '.join(duplicates)}")

        if sum(service.expose is not None for service in self.services) != 1:
            raise ValueError("exactly one service must have expose")
        if set(validated_ids) != set(objective_ids):
            raise ValueError("validation must have exactly one entry for each objective")
        types = {objective.id: objective.type for objective in self.objectives.items}
        for validator in self.validation:
            if validator.type != types[validator.objective]:
                raise ValueError(f"the type of objective {validator.objective} does not match")
            if isinstance(validator, CheckValidator) and validator.service not in {
                service.name for service in self.services
            }:
                raise ValueError(f"validation uses unknown service {validator.service}")
        for hint in self.hints:
            if hint.objective is not None and hint.objective not in objective_ids:
                raise ValueError(f"hint {hint.id} refers to unknown objective {hint.objective}")

        total = sum(objective.points for objective in self.objectives.items)
        if self.points != total:
            raise ValueError(f"points is {self.points}, but the objectives add up to {total}")
        if sum(hint.cost for hint in self.hints) > self.points:
            raise ValueError("hints cost more than the challenge is worth")
        if not any(objective.required for objective in self.objectives.items):
            raise ValueError("at least one objective must be required")
        return self
