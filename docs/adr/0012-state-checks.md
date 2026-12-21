# ADR 0012: Objectives that are checked in the lab

**Status:** Accepted\
**Date:** 2026-12-21

## Context

Some tasks have no flag to find, such as repairing a permission. ADR 0005
left room for more validator types.

## Decision

Add the validator type `check`. The manifest names a service and a command.
When the player selects **Check my work**, the provisioning service runs the
command in that service. Exit status 0 means that the objective is met.

-   The command comes only from the manifest. The API sends an instance ID
    and an objective ID.
-   It runs with the restrictions of the container and is stopped after 5
    seconds. The image needs the `timeout` command.
-   Checks and flags share the limit of 10 attempts per minute, and points
    follow the same rules.
-   If the check cannot run, the player is told so. Nothing is recorded as
    wrong.

## Alternatives

-   **Checks that run by themselves in the background.** Convenient, but
    they cost resources all the time and hide what is being judged.
-   **Python plugins in the platform.** More flexible, but would run
    challenge code outside the lab.

## Consequences

-   The check runs beside the player, with the same user. The root
    filesystem is read-only, so its programs cannot be replaced, but a
    player with code execution could find other ways to fool a check. This
    is acceptable because scores are for motivation (ADR 0010).
