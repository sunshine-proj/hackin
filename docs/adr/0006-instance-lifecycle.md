# ADR 0006: Instance ownership and lifecycle

**Status:** Accepted\
**Date:** 2026-12-21

## Context

The PRD left open whether players share instances, and did not say how
stopping differs from destroying. Starting a lab can take a minute, and the
API, the provisioning service, or Docker can fail at any point.

## Decision

-   Each instance belongs to one player. A player can have one active
    instance, and the platform allows four in total by default
    (`HACKIN_MAX_INSTANCES`).
-   The states are:

    ``` text
    starting -> running -> stopping -> stopped, failed, or expired
    ```

-   **Stopping destroys the lab.** Labs keep no data, so there is nothing
    to preserve and no separate destroy action. The database record stays.
-   Resetting recreates the lab with the same address and the same end
    time.
-   PostgreSQL holds the intended state. Requests only change that record.
    A supervisor in the API compares it with the work to be done every
    second and calls the provisioning service.
-   Every provisioning call can be repeated. Starting always begins by
    removing what exists, and a failed removal is retried until it works.

## Alternatives

-   **Shared instances.** Use fewer resources, but players would disturb
    each other and see each other's progress.
-   **Pause on stop.** Resumes faster, but keeps vulnerable containers and
    their networks around.
-   **Start labs within the request.** Simpler, but a restart would leave
    labs that nobody tracks.
-   **A job queue.** Adds infrastructure that one API process does not
    need (ADR 0001).

## Consequences

-   Interrupted work continues by itself after a restart.
-   Changes take up to a second to begin, so the UI polls.
-   The supervisor assumes one API process.
-   A running lab is not checked again until it expires. If its container
    stops, or the platform is taken down and up again, the player must
    reset it. Phase 5 adds this reconciliation.
