# ADR 0020: Game levels reuse published challenges

**Status:** Accepted\
**Date:** 2026-12-23

## Context

Phase 13 adds a game of 30 levels in a locked path (ADR 0019). The levels can
be new challenges that tell one story, or published challenges in a new order.
MySQL and Python appear in the plan, but there was no example application for
them.

## Decision

-   Levels are published challenges. A new challenge is built only where no
    published one teaches the topic of a level.
-   A new challenge for a level follows the same rules as any other, and is
    built from an example application, as in ADR 0016.
-   `example-apps/booking-service` is the example application for Python and
    MySQL: ferry bookings in Flask, with a MySQL 8.4 database. Its database
    account may read departures and add bookings, and nothing else.
-   Level 10, `beginner-python-debug-pages-001`, is the first challenge built
    from it.

## Alternatives

-   **New levels with one story.** A better game, but 30 new labs repeat the
    topics of Phase 11 and take far longer to build and test.
-   **Python and MySQL written into each level.** No shared code to keep sound,
    but every level would start from nothing, without a test of ordinary use.

## Consequences

-   The levels have no common story. Each keeps its own scenario.
-   A level is locked everywhere, including in other paths. Players reach the
    reused challenges only through the game, in order.
-   Changing a reused challenge changes a level of the game too.
