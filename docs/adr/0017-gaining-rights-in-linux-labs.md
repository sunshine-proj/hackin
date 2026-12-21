# ADR 0017: Gaining rights in Linux labs

**Status:** Accepted\
**Date:** 2026-12-21

## Context

Some Linux challenges are about rights that somebody should not have, such as
a `sudo` rule that allows too much. Labs run as one ordinary user without
capabilities, and `no-new-privileges` turns off `sudo` and set-user-ID
programs. These rules protect the player's computer (ADR 0008) and must not be
weakened.

## Decision

-   "More rights" means the rights of another service of the same lab, and
    never those of root. That service runs in its own container, as its own
    user, and holds what the player is looking for.
-   The player reaches it over the lab's network, through an interface that
    stands for the weakness. For example, a job service accepts the names of
    jobs, and its rules allow more than intended.
-   Tasks about finding and judging rules use copies of system files, as
    `intermediate-linux-account-audit-001` does.
-   Weaknesses of the kernel or of Docker are never part of a lab.

## Alternatives

-   **Allowing `sudo` in some labs.** Closer to reality, but it needs root in
    the container and gives up two of the protections.
-   **Waiting for virtual machines.** The right place for real root access. It
    remains a future item of Phase 6.

## Consequences

-   Players learn the reasoning, but not the exact commands of a real server.
    The guides must say so.
-   These labs need two services, which share the limits of one lab.
