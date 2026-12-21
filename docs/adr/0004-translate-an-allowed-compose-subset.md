# ADR 0004: Translate an allowed Compose subset for the Docker SDK

**Status:** Accepted\
**Date:** 2026-12-21

## Context

Challenges describe their services in Compose files, but the Docker SDK
for Python cannot run Compose files. Compose also has many options that
weaken isolation, and new versions add more.

## Decision

Parse each file into a strict model that accepts only listed keys. The
provisioning service will create containers from that model through the
Docker SDK. It will never run `docker compose` on a challenge file.

The rules are in `challenge-schema/hackin_challenges/compose.py`. In
short: images are pinned, users are numeric and not root, resource limits
and health checks are required, and ports, volumes, networks,
capabilities, and variable interpolation are not accepted.

## Alternatives

-   **Run the `docker compose` CLI after checking the file.** Less code,
    but the check and Compose could read the same file differently, and
    every new Compose option would need review.
-   **Define our own service format.** Avoids confusion about what is
    supported, but authors could not use familiar syntax or tools.

## Consequences

-   A setting that is not modelled cannot reach Docker.
-   Phase 2 must implement builds, startup order, and health checks.
-   Data lives in the container or in tmpfs, so a reset needs no volume
    cleanup.
-   Some labs, such as those that need root, will not fit. Extending the
    policy requires a new ADR and tests.
