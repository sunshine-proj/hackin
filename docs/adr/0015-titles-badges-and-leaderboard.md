# ADR 0015: Titles, badges, streaks, and the leaderboard

**Status:** Accepted\
**Date:** 2026-12-21

## Context

The PRD asks for ranks, badges, streaks, achievements, and a leaderboard,
without defining them.

## Decision

-   Calculate everything from recorded progress. Nothing is stored.
-   **Titles** depend on total points: Newcomer, Explorer (50), Investigator
    (200), Specialist (400), and Expert (750).
-   **Streaks** count days in a row with a completed objective, in UTC. A
    streak ends after a full day without one.
-   **Badges** reward a first objective, a first challenge, a challenge
    without paid hints, a bonus objective, three categories, three days in a
    row, and completing everything.
-   The **leaderboard** shows every player with progress to every signed-in
    player. Equal totals share a place.

"Ranks" in the PRD are the titles, and "achievements" are the badges.

## Alternatives

-   **Store badges when they are earned.** They could never be lost, but
    each new rule would need a migration of old progress.

## Consequences

-   "Completionist" can be lost when a new challenge is published.
-   Flags are fixed (ADR 0010), so the leaderboard cannot prove skill.
-   A day may change at an unexpected local time.
