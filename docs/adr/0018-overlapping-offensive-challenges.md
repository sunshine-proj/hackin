# ADR 0018: Keep overlapping challenges, with separate tasks

**Status:** Accepted\
**Date:** 2026-12-21

## Context

The 54 offensive placeholders come in groups of three for each technology and
level. Within a group, titles and descriptions often overlap, for example in
the three about row security in PostgreSQL.

## Decision

-   Keep all 54 and their IDs. The tables in `ROADMAP.md` give each one a task
    of its own.
-   Within a group, `001` is built first. `002` and `003` must need another
    technique, and not only another flag.
-   If this turns out to be impossible, the challenge stays hidden, and the
    roadmap says why. It is not published to complete the number.
-   New content comes with a new name, a new description, and a higher
    `content_version`.

## Alternatives

-   **Merging each group into one challenge.** Less work, and 18 longer
    challenges. But short ones suit beginners, and progress is saved for each
    challenge.

## Consequences

-   This is the more expensive choice. The groups can still be merged before
    they are published, because nobody has completed a hidden challenge.
