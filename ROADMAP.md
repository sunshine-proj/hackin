# Roadmap --- Hackin

Development phases and tasks for Hackin. Phases follow
[PRD.md](PRD.md) section 16, and "AC" numbers refer to the MVP
acceptance criteria in PRD section 13. Phases 0--5 make up the MVP.

Check a task off only when it meets the definition of done in
[AGENTS.md](AGENTS.md) section 11, including its tests and
documentation. Start a phase once the previous phase's exit criteria are
met. Tasks marked **Decide** need an ADR in `docs/adr/` before the work
that depends on them.

## Phase 0 --- Repository foundation

**Goal:** a clean checkout starts an empty but healthy platform.

### Decisions

-   [x] **Decide** whether Redis is needed in the first release or
    deferred. *Deferred (ADR 0001).*
-   [x] **Decide** whether the provisioning service runs on the same
    machine or a dedicated lab VM. *Same machine (ADR 0002).*

### Tasks

-   [x] Create the repository layout and `.gitignore`.
-   [x] Scaffold the FastAPI backend with typed configuration and
    structured logging.
-   [x] Scaffold the React frontend with strict TypeScript and choose its
    test tooling.
-   [x] Scaffold the provisioning service as a separate component with a
    narrow internal API.
-   [x] Add PostgreSQL and a database migration tool.
-   [x] Write the platform `docker-compose.yml` with health checks and
    separate networks.
-   [x] Add `.env.example` covering every environment variable.
-   [x] Add `/api/health` and health checks for the other platform
    services.
-   [x] Set up CI for formatting, linting, type checks, and unit tests.
-   [x] Document the start and stop commands in the README.

**Exit criteria:** the documented commands start the platform from a
clean checkout, all health checks pass, and CI is green (AC 1).

## Phase 1 --- Catalog, definitions, and authentication

**Goal:** a signed-in player can browse validated challenges.

### Decisions

-   [x] **Decide** the authentication approach, and whether the first
    release is single-user or supports multiple trusted users.
    *Local password accounts, multiple trusted users (ADR 0003).*
-   [x] **Decide** how challenge Compose files are run: through the
    `docker compose` CLI, or by translating an allowed subset for the
    Docker SDK. *Translate an allowed subset (ADR 0004).*
-   [x] **Decide** the manifest schema and validator interface, including
    prerequisites, content version, and `name` versus `title`.
    *Schema version 1 (ADR 0005).*

### Tasks

-   [x] Add models and migrations for users, challenges, objectives, and
    hints.
-   [x] Implement authentication, including secure password hashing if
    passwords are used, session protection, and rate limiting.
-   [x] Add login, logout, and session routes to the API and to PRD
    section 12.
-   [x] Implement the versioned `challenge.yml` schema.
-   [x] Implement the Compose allowlist policy, rejecting unknown and
    unsafe settings.
-   [x] Add a challenge validation command that does not require Docker.
-   [x] Build the catalog loader, which reports invalid manifests clearly
    and hides them from players.
-   [x] Add the challenge list and detail endpoints without exposing
    flags or validation data.
-   [x] Build the catalog page with category and difficulty filters.
-   [x] Build the challenge detail page with sanitized Markdown.
-   [x] Test malformed manifests, unsafe Compose settings,
    authentication, and secret exposure.

**Exit criteria:** a user can authenticate and browse the catalog, and
manifests can be validated without starting Docker (AC 2, 4).

## Phase 2 --- Lifecycle engine

**Goal:** a player can safely run one example challenge from start to
cleanup.

### Decisions

-   [x] **Decide** whether challenge instances are per user or shared.
    *Per user (ADR 0006).*
-   [x] **Decide** the proxy routing model: subdomain, path, or local
    port. Labs must not share the platform's hostname, or browsers would
    send them its session cookie (ADR 0003).
    *A subdomain of `localhost` per instance (ADR 0007).*
-   [x] **Decide** how the proxy discovers routes and reaches isolated
    challenge networks without unnecessary Docker API access.
    *Route files and per-lab connections (ADR 0007).*
-   [x] **Decide** how storage limits are enforced where Docker disk
    quotas are unavailable.
    *Read-only filesystems with tmpfs (ADR 0008).*
-   [x] **Decide** the lifecycle states and the difference between stop
    and destroy. *Stopping destroys the lab (ADR 0006).*

### Tasks

-   [x] Add models and migrations for challenge instances and audit
    events.
-   [x] Create one minimal, safe example challenge.
-   [x] Start instances with unique IDs, resource labels, and isolated
    networks without outbound internet access.
-   [x] Enforce CPU, memory, PID, storage, and lifetime limits.
-   [x] Apply container hardening: dropped capabilities,
    `no-new-privileges`, and non-root users where possible.
-   [x] Enforce a basic limit on active instances per player.
-   [x] Implement readiness checks with a startup timeout.
-   [x] Publish only approved routes through the proxy.
-   [x] Implement idempotent stop, reset, and destroy operations.
-   [x] Expire instances automatically and clean up after partial
    failures.
-   [x] Add instance endpoints with ownership checks, including one that
    lists the player's active instances.
-   [x] Show whether each challenge can currently be started.
-   [x] Add start, stop, and reset controls with status, progress, and
    error messages.
-   [x] Add Docker integration tests for lifecycle, failure cleanup, and
    network isolation that remove their own resources.

**Exit criteria:** a player can start, open, stop, and reset the example
challenge. Expired and failed instances leave nothing behind, and
challenge containers cannot reach the platform database or Docker socket
(AC 5, 6, 11, 12, 13).

## Phase 3 --- Objectives and scoring

**Goal:** players can complete objectives, use hints, and earn points.

### Decisions

-   [x] **Decide** the scoring rules: hint deductions, minimum score, and
    what completes a challenge. *See ADR 0009.*
-   [x] **Decide** whether flags are generated per instance or fixed per
    challenge version, and how they are stored.
    *Fixed per version, stored as hashes (ADR 0010).*

### Tasks

-   [x] Add models and migrations for progress, submissions, and score
    events.
-   [x] Implement the server-side flag validator.
-   [x] Rate-limit flag submissions.
-   [x] Support ordered and unordered objectives and enforce
    prerequisites.
-   [x] Award points once per objective in a single database transaction.
-   [x] Implement hint reveal with a one-time point deduction.
-   [x] Add the progress and score endpoints.
-   [x] Add flag submission, hints, and completion feedback to the
    challenge page.
-   [x] Build the dashboard with total points, completed challenges, and
    active instances.
-   [x] Test correct, incorrect, malformed, repeated, unauthorized,
    expired-instance, and rate-limited submissions.
-   [x] Test repeated hint reveals, score transaction rollback, and
    persistence across a platform restart.

**Exit criteria:** correct flags award points exactly once, incorrect
flags award none, hint costs apply once, and progress survives a restart
(AC 7, 8, 9, 10).

## Phase 4 --- Initial challenge pack

**Goal:** the five MVP challenges are playable from start to finish.

### Decisions

-   [x] **Decide** how players work in the Linux filesystem lab. It needs a
    shell, but labs only offer HTTP and the browser terminal is post-MVP.
    *The browser terminal was brought forward (ADR 0011).*

### Challenges

-   [x] Build `beginner-linux-filesystem-001`.
-   [x] Build `beginner-http-basics-001`.
-   [x] Build `beginner-sql-injection-001`.
-   [x] Build `intermediate-python-input-001`.
-   [x] Build `intermediate-node-api-001`.

### Checks for the full pack

-   [x] Every challenge includes the content required by PRD section 8.
-   [x] Image versions are pinned and builds are reproducible.
-   [x] Every manifest and Compose file passes validation.
-   [x] Every challenge has been launched, solved, reset, and destroyed.
-   [x] Player APIs do not expose solutions or maintainer notes.

**Exit criteria:** all five challenges appear in the catalog and can be
solved using their player guides (AC 3).

## Phase 5 --- Polish and security review

**Goal:** the MVP is ready for a trusted local operator.

### Tasks

-   [x] Reconcile stale instances and orphaned resources after a restart,
    including running labs whose containers or proxy connection are gone.
-   [x] Add a cleanup command limited to Hackin-labeled resources and
    images.
-   [x] Finalize resource and concurrency quotas.
-   [x] Add operational diagnostics with secret redaction.
-   [x] Add an end-to-end test covering catalog, start, solve, score, and
    reset.
-   [x] Check catalog and provisioning times against the PRD performance
    targets.
-   [x] Check keyboard access, contrast, and status labels.
-   [x] Complete a security review using the `SKILLS.md` checklist and
    resolve serious findings. *See docs/security-review.md.*
-   [x] Complete the README: installation, operation, challenge
    authoring, and security limitations.
-   [x] Select a license before distributing Hackin. *Apache 2.0.*
-   [x] Verify all 15 MVP acceptance criteria from a clean checkout.
    *See docs/mvp-acceptance.md.*

**Exit criteria:** all MVP acceptance criteria pass, including test
coverage and documentation (AC 14, 15).

## Phase 6 --- Post-MVP

**Goal:** extend Hackin beyond the local MVP. The first list is
done. The second is not scheduled, because each item needs a decision about
hardware, rules, or reviewers first.

### Next release (P1)

-   [x] Multiple player accounts with independent instances.
-   [x] Multiple concurrent instances per player, subject to quotas.
-   [x] Admin UI for roles, challenge publishing, and instance
    inspection.
-   [x] Admin tools to preview and validate challenge packs.
-   [x] Learning paths, tags, and search.
-   [x] Challenge pack import and export.
-   [x] Additional validators, such as controlled state checks.
-   [x] Optional objectives and bonus points.
-   [x] Leaderboards, ranks, badges, streaks, and achievements.

### Future

-   [x] Browser terminal with a narrowly scoped gateway. *Done in Phase 4
    (ADR 0011).*
-   [ ] Disposable VM or microVM backends for higher-risk labs.
-   [ ] Teams, tournaments, and scheduled events.
-   [ ] Independent isolation review before any public or untrusted use.
