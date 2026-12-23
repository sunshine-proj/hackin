# ADR 0019: Levels that open in order

**Status:** Accepted\
**Date:** 2026-12-23

## Context

Phase 13 adds a game of 30 levels, from the easiest to the hardest. A player
has to complete each level before the next one opens. Until now, every
published challenge was open, and learning paths were only suggested orders.

## Decision

-   A learning path in `challenges/paths.yml` can set `locked: true`. Such a
    path is a game, and its challenges are its levels.
-   A level is open when the level before it in the path is completed, which
    means that all its required objectives are done. The first level is
    always open.
-   A challenge may be a level of at most one locked path. It may also appear
    in ordinary paths, where it shows as locked too.
-   Hidden levels are skipped. Unpublishing a level does not lock the levels
    after it.
-   The server enforces the lock. While a level is locked, players can see its
    name, description, and learning objectives, but not its guide, objectives,
    or hints. Starting a lab, revealing a hint, submitting a flag, and checking
    an objective are refused with `403`. This also covers labs that were
    started before the level was locked.
-   Responses name the level to complete first in `locked_by`. Paths say
    whether they are locked.
-   Administrators are never locked out, so that they can test any level.
-   The lock is computed on each request from completed objectives. Nothing
    new is stored, and no migration is needed.

## Alternatives

-   **A field in each manifest that names the challenge before it.** Each
    challenge would carry the order of the game, and reordering would touch
    many files. A path already holds the order in one place.
-   **Locks only in the browser.** Simple, but players could start any level
    through the API. AGENTS.md forbids trusting the browser for progress.
-   **Storing which levels are open.** Faster for very large catalogs, but the
    stored state could disagree with completions after a path changes.

## Consequences

-   The rule depends on the order in `paths.yml`. Moving a level moves its
    lock with it, for players who already began.
-   Locking a path that players already used can lock levels they had
    started. Their points stay, but they cannot continue until they complete
    the level before.
-   The end-to-end test must play the levels of a game in order, or as an
    administrator.
