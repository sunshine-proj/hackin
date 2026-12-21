# ADR 0006: Instance ownership and lifecycle

**Status:** Accepted\
**Date:** 2026-12-21

## Context

The PRD left open whether players share instances, and did not say how
stopping differs from destroying. Starting a lab can take a minute, and the
API, the provisioning service, or Docker can fail at any point.

## Decision

-   Each instance belongs to one player. By default, a player can have two
    active instances (`HACKIN_MAX_INSTANCES_PER_PLAYER`), but only one for
    each challenge, and the platform allows four in total
    (`HACKIN_MAX_INSTANCES`). *Until Phase 6, a player could have one.*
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
-   Every 15 seconds the supervisor compares the labs that exist with the
    records. It removes labs without an active record, reconnects labs
    that lost the proxy, for example because the platform was taken down
    and up again, and fails labs whose containers have stopped. A lab must
    be found broken twice in a row, because it may be in the middle of a
    reset.
