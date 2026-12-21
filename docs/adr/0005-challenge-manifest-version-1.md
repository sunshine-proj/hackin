# ADR 0005: Challenge manifest schema version 1

**Status:** Accepted\
**Date:** 2026-12-21

## Context

The PRD and `AGENTS.md` list the fields a manifest needs but differ in
places: `title` or `name`, whether prerequisites are included, and how
content is versioned. The way objectives are validated was also open.

## Decision

-   Define the schema as strict Pydantic models in the shared
    `challenge-schema` package. Unknown keys are errors.
-   Use `name`, include `prerequisites`, and add `content_version` and
    `published`.
-   Give each objective exactly one entry in `validation`, with a `type`
    that selects the validator. Version 1 has only `flag`, which holds the
    SHA-256 hash of a flag written as `HACKIN{...}`.
-   Reject a manifest or guide that contains one of its expected flags.
-   Load definitions from the backend image at startup and copy the public
    parts into PostgreSQL. Validation data is never copied there.
-   Hide a challenge that becomes invalid, unpublished, or removed, but
    keep its row so that progress can refer to it.

## Alternatives

-   **JSON Schema.** Independent of Python, but the cross-field and
    Compose rules would still need code.
-   **Mount the challenge directory.** Edits would appear without a
    rebuild, but the platform would need a host mount.

## Consequences

-   Publishing a change means rebuilding with
    `docker compose up -d --build --wait`.
-   Flag hashes can be guessed offline by anyone with the repository, so
    flags must be long and random.
-   Phase 3 may add flags generated per instance as another validator
    option. Incompatible changes need schema version 2.
