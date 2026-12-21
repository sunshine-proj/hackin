# ADR 0009: Scoring rules

**Status:** Accepted\
**Date:** 2026-12-21

## Context

The PRD asks for points per objective and one-time deductions for hints,
but not when a hint is charged, whether a score can become negative, or
what completes a challenge.

## Decision

-   A completed objective awards its full points once per player, no
    matter how often the lab is started or the flag submitted.
-   Revealing a hint deducts its cost once. A hint is free once the
    objective it helps with is complete, or the whole challenge for a
    general hint.
-   A challenge's score is never below zero. A player's total is the sum
    of their challenge scores.
-   A challenge is complete when all its required objectives are. Optional
    objectives add points but are not needed.
-   In an ordered challenge, an objective opens when every required
    objective before it is complete.
-   Points are rows in an append-only ledger with a unique constraint for
    each player, challenge, and objective or hint. Totals are calculated
    from it. An attempt, its completion, and its points are saved in one
    transaction.

## Alternatives

-   **Deduct hints from the objective's points when it is solved.** Never
    gives a negative score, but players would see the cost only later.
-   **Allow negative scores.** Simpler, but discourages beginners from
    using hints.
-   **Store a running total.** Faster to read, but it can disagree with
    the history.

## Consequences

-   A hint revealed before any points are earned shows its cost only once
    points are earned in that challenge.
-   Changing a challenge does not change points already awarded. Adding a
    required objective makes the challenge incomplete again.
