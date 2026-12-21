# ADR 0003: Local password accounts with server-side sessions

**Status:** Accepted\
**Date:** 2026-12-21

## Context

Protected operations need authentication, and Phase 2 needs an owner for
each instance. Hackin runs on one workstation over plain HTTP on loopback,
for one operator and a few trusted players, without external accounts.

## Decision

-   Support multiple trusted users with `player` and `admin` roles.
-   The operator creates accounts from the command line. There is no
    self-registration, default account, or default password.
-   Hash passwords with Argon2id.
-   Keep sessions in PostgreSQL, storing only a hash of each token. They
    end after 12 hours, at sign-out, or when the password changes.
-   Send the token in an `HttpOnly`, `SameSite=Strict` cookie limited to
    `/api`.
-   Reject state-changing requests whose `Origin` does not match the host.
-   Allow 5 sign-in attempts per account and 50 overall in 5 minutes. A
    successful sign-in resets the account's count.

## Alternatives

-   **Development mode without sign-in.** Simplest, but MVP acceptance
    requires authentication, and ownership checks would go untested.
-   **Signed stateless tokens.** Avoid a database lookup, but cannot be
    revoked immediately.

## Consequences

-   **Labs must not share the platform's hostname.** Cookies ignore ports,
    so a lab on `127.0.0.1` with another port would receive the session
    cookie. The Phase 2 routing decision must give labs a different
    hostname.
-   The cookie is not marked `Secure`, because the platform uses HTTP on
    loopback. Serving Hackin over a network needs HTTPS and that flag.
-   Rate limits are held in memory, so they reset when the API restarts
    (ADR 0001). Someone who can reach the platform can lock an account out
    for up to 5 minutes at a time.
