# ADR 0001: Defer Redis

**Status:** Accepted\
**Date:** 2026-12-21

## Context

The PRD allows Redis for ephemeral coordination, rate limiting, or
background jobs, but only when justified. The MVP serves one local
operator and a few trusted players from a single API instance.

## Decision

Leave Redis out of the first release. Keep state that must survive a
restart, such as instance expiry and submission history, in PostgreSQL.

## Alternatives

-   **Add Redis now.** This gives ready-made rate limiting and queues, but
    adds a service to secure and operate before anything needs it.

## Consequences

-   The platform has one data store to run, back up, and secure.
-   Rate limits and background work must use PostgreSQL or process
    memory. In-memory limits reset on restart and assume one API process.
-   Reconsider this if the API needs more than one process, or if
    PostgreSQL proves unsuitable for coordination.
