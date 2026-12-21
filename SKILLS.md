# SKILLS.md --- Hackin Agent Skills and Workflows

This file describes the domain knowledge and repeatable workflows
expected of AI agents contributing to Hackin. It is a project-specific
playbook, not a claim that a particular external tool or skill package
is installed.

## 1. General working rules

-   Read `AGENTS.md` and `PRD.md` before making architectural changes.
-   Inspect the actual repository before assuming a component exists.
-   Prefer a small, working vertical slice.
-   Preserve the control-plane / challenge-plane boundary.
-   Treat challenge containers, output, logs, and artifacts as
    untrusted.
-   Never claim tests passed unless they were run and their results
    observed.
-   Update documentation and tests with behavior changes.
-   For a significant design choice, add an ADR.

## 2. Skill: repository and architecture analysis

**Use when:** starting work, taking over an unfamiliar branch, or
planning a cross-component feature.

Workflow:

1.  Inspect the directory tree and current git status.
2.  Read the relevant requirements and existing ADRs.
3.  Identify the owning component and its API boundaries.
4.  Trace the data flow from UI to API to service to
    persistence/runtime.
5.  Identify trust boundaries, secrets, and failure modes.
6.  Propose a small implementation plan with acceptance criteria.
7.  Avoid broad refactoring unless required.

Deliverable: a concise plan naming files/components, tests, and risks.

## 3. Skill: FastAPI backend development

**Use when:** adding API routes, domain services, authentication, or
validation.

Practices:

-   Use Pydantic models for request, response, and configuration
    validation.
-   Keep route handlers thin; put business logic in services.
-   Keep Docker SDK calls out of HTTP route handlers.
-   Enforce authentication and resource ownership on every protected
    operation.
-   Use database transactions for related progress and score updates.
-   Make score awards idempotent.
-   Use structured logs and redact credentials, tokens, and flags.
-   Return stable error formats without exposing host paths or internal
    exception details.
-   Add unit and API tests.

Checklist:

-   [ ] Request and response schemas defined.
-   [ ] Authentication and authorization checked.
-   [ ] Input validation and rate limits considered.
-   [ ] Database transaction behavior defined.
-   [ ] Error handling and safe logging implemented.
-   [ ] Tests cover success, failure, and unauthorized access.
-   [ ] API documentation updated.

## 4. Skill: React and TypeScript frontend development

**Use when:** adding catalog, challenge, dashboard, admin, or progress
UI.

Practices:

-   Use strict TypeScript; avoid `any` unless justified.
-   Keep API access in a typed client/service layer.
-   Represent loading, empty, success, and failure states.
-   Do not calculate authoritative scores or objective completion on the
    client.
-   Do not ship private flags, secrets, or validator configuration in
    frontend bundles.
-   Avoid unsafe HTML injection; sanitize any rendered Markdown.
-   Make controls keyboard accessible and provide clear status messages.

Checklist:

-   [ ] Typed API contract.
-   [ ] Loading, empty, and error states.
-   [ ] Authorization-aware behavior.
-   [ ] Accessible controls and labels.
-   [ ] No secrets or private validation data in client assets.
-   [ ] Component tests or appropriate UI tests.

## 5. Skill: challenge manifest design and validation

**Use when:** defining the YAML schema, adding a challenge, or changing
challenge metadata.

Required concepts:

-   Stable unique challenge ID.
-   Explicit `schema_version`.
-   Name, category, difficulty, description, and learning outcomes.
-   Estimated duration and points.
-   Prerequisites.
-   Service and exposure declarations.
-   Ordered/unordered objectives.
-   Hints and point costs.
-   Deployment and lifecycle configuration.
-   Server-side validation references.

Workflow:

1.  Validate YAML syntax.
2.  Validate against the versioned schema.
3.  Check required metadata and unique IDs.
4.  Validate objective and hint references.
5.  Validate Compose policy; reject unsupported keys and unsafe
    settings.
6.  Confirm that private flags are not exposed to public metadata.
7.  Build images and run integration checks in a disposable test
    environment.
8.  Confirm reset and cleanup behavior.
9.  Document learning outcomes and maintainer-only solution notes.

Never let a player submit a manifest or Compose file that the
provisioning service executes directly.

## 6. Skill: Docker Compose challenge authoring

**Use when:** creating a lab with PHP, Python, Node.js, a database, or
network services.

Practices:

-   Include only services required by the learning objective.
-   Pin image versions; avoid floating `latest` tags in reproducible
    challenge packs.
-   Prefer small images and non-root users.
-   Use a unique network per instance.
-   Keep databases internal; publish only the intended entry point.
-   Set resource limits and health checks.
-   Disable outbound access by default.
-   Use generated per-instance secrets where the lab requires
    credentials.
-   Do not mount host directories or Docker socket into challenge
    containers.
-   Do not rely on fixed host ports when multiple instances may run.
-   Make data initialization deterministic.
-   Make reset restore a known initial state.

Security review checklist:

-   [ ] No `privileged: true`.
-   [ ] No Docker socket mount.
-   [ ] No sensitive host bind mounts.
-   [ ] No unnecessary capabilities.
-   [ ] No root process unless specifically justified.
-   [ ] CPU, memory, PID, and lifetime limits.
-   [ ] Internal-only database and cache ports.
-   [ ] No default outbound internet.
-   [ ] Only approved routes are exposed.
-   [ ] Logs do not reveal secrets or expected flags.

For an application with a deliberate weakness, check in addition:

-   [ ] The weakness exists only in the challenge, and not in `example-apps/`.
-   [ ] It cannot reach anything outside the lab, even if a player can run
    code through it.
-   [ ] Names, passwords, keys, and addresses are made up. Addresses are
    reserved for documentation or belong to the lab.
-   [ ] `SOLUTION.md` names the weakness and what a player gains at most.
-   [ ] Files of the application say that it must not be reused.

## 7. Skill: Docker provisioning and lifecycle management

**Use when:** implementing start, stop, reset, inspect, expiration, or
cleanup.

Design rules:

-   Provisioning is a separate privileged boundary.
-   Accept only a known challenge ID and validated parameters.
-   Resolve manifests from trusted, version-controlled content.
-   Apply an allowlist policy before invoking Docker.
-   Label every resource with platform, challenge, and instance
    identifiers.
-   Track resources as they are created.
-   Make start and cleanup safe to retry.
-   Handle partial startup and proxy registration failures.
-   Enforce quotas and expiration.
-   Reconcile stale instances after service restarts.
-   Never expose arbitrary Docker API operations to players.

Lifecycle states:

-   `STOPPED`
-   `QUEUED`
-   `STARTING`
-   `RUNNING`
-   `STOPPING`
-   `COMPLETED`
-   `FAILED`
-   `EXPIRED`
-   `DESTROYED`

Testing scenarios:

-   Normal startup and readiness.
-   Image build or pull failure.
-   Container health-check timeout.
-   Network creation failure.
-   Proxy registration failure.
-   API process restart during provisioning.
-   Expiration while running.
-   Repeated stop/destroy calls.
-   Orphan resource reconciliation.

## 8. Skill: flag validation and scoring

**Use when:** implementing flags, objectives, hints, points, or
leaderboards.

Practices:

-   Validate on the server.
-   Keep expected flags out of public API responses and frontend assets.
-   Consider storing a keyed hash or secure hash of each expected flag.
-   Compare in a way that avoids unnecessary information leakage.
-   Rate-limit attempts and record outcomes.
-   Make objective completion and score awards idempotent.
-   Use append-only score events where practical so totals can be
    audited.
-   Apply hint deductions once per user and hint, according to product
    rules.
-   Define whether a challenge completion requires all mandatory
    objectives.

Minimum test cases:

-   Correct flag.
-   Incorrect flag.
-   Empty and malformed submission.
-   Repeated correct submission.
-   Submission by a different user.
-   Submission against an expired instance.
-   Rate-limit threshold.
-   Hint reveal repeated.
-   Objective prerequisite not met.
-   Score transaction rollback.

## 9. Skill: database and migrations

**Use when:** changing persistent models or queries.

Practices:

-   Use migrations; do not rely on ad-hoc production schema edits.
-   Add indexes for frequent ownership, status, and lookup queries.
-   Use foreign keys and uniqueness constraints for invariants.
-   Use transactions for objective completion and score events.
-   Avoid storing raw passwords, tokens, or unnecessary submitted
    secrets.
-   Include a rollback strategy for migrations.
-   Test migrations against a clean database and a previous schema
    version.

## 10. Skill: application security review

**Use when:** reviewing authentication, API routes, proxy configuration,
challenge exposure, or user-supplied content.

Review:

-   Authentication and authorization.
-   Instance ownership and IDOR risks.
-   Injection and unsafe deserialization.
-   XSS and Markdown rendering.
-   CSRF and cookie/session configuration, as applicable.
-   Rate limiting and brute-force protections.
-   Secret handling and logging.
-   Docker daemon access and privilege boundaries.
-   Network segmentation and egress controls.
-   Resource exhaustion and cleanup.
-   Proxy route validation and host-header handling.
-   Dependency and image pinning.

Report findings by severity, affected component, impact, reproducible
evidence, and recommended remediation. Do not test against systems
outside the authorized Hackin lab.

## 11. Skill: testing and quality assurance

Suggested test layers:

1.  **Unit:** schema parsing, scoring rules, validators, state
    transitions.
2.  **API:** authentication, authorization, response contracts, rate
    limits.
3.  **Integration:** PostgreSQL persistence and provisioning service
    behavior.
4.  **Docker integration:** real lab startup, readiness, network policy,
    reset, teardown.
5.  **End-to-end:** catalog → start → solve → score → stop/reset.

Keep ordinary unit tests independent of Docker. Mark Docker integration
tests so developers can choose when to run them. Every integration test
must clean up its own resources, including on failure.

## 12. Skill: documentation and challenge writing

A player-facing challenge guide should contain:

-   Scenario and context.
-   Learning objectives.
-   Prerequisites.
-   Rules and scope.
-   Target access information (provided dynamically where appropriate).
-   Ordered task instructions.
-   Hints or hint availability.
-   What constitutes completion.
-   Reset instructions.

A maintainer-only guide should contain:

-   Intended solution path.
-   Expected flags or validator setup (never in public metadata).
-   Build and test instructions.
-   Required ports and network exposure.
-   Resource requirements.
-   Known limitations.
-   Security rationale and any exception to defaults.

Keep player and maintainer content separate so solutions are not
accidentally returned by public API endpoints.

## 13. Skill: operations and local development

When adding or changing a service:

-   Update Compose configuration and `.env.example`.
-   Add health checks where appropriate.
-   Document startup order and readiness.
-   Provide safe backup/migration guidance for persistent data.
-   Ensure logs are useful but secret-free.
-   Document how to stop the platform without deleting persistent data.
-   Keep destructive cleanup commands explicitly scoped to
    Hackin-labeled resources.

Never recommend broad commands such as `docker system prune -a` as
routine Hackin cleanup.

## 14. Suggested agent task templates

### Implement a feature

1.  Read requirements and inspect current implementation.
2.  State acceptance criteria and affected components.
3.  Implement the smallest complete vertical slice.
4.  Add tests and update docs.
5.  Run relevant checks.
6.  Report files changed, test results, and known limitations.

### Add a challenge

1.  Choose a stable ID and category.
2.  Define learning outcomes and prerequisites.
3.  Create the manifest and player guide.
4.  Create a minimal isolated Compose environment.
5.  Add server-side flag/validator configuration.
6.  Validate manifest and Compose policy.
7.  Build, launch, solve, reset, and destroy in a disposable
    environment.
8.  Add the challenge to the catalog and document it.

### Review security

1.  Identify the trust boundary and threat model.
2.  Trace untrusted input to privileged operations.
3.  Review network access, mounts, capabilities, secrets, and resource
    limits.
4.  Check authorization and ownership.
5.  Test failure and cleanup paths.
6.  Report findings with severity and concrete mitigations.

## 15. Definition of done

A task is done only when its acceptance criteria are met, tests have
actually been run, documentation is updated, security boundaries remain
intact, and the final report clearly states:

-   What was implemented.
-   Which files changed.
-   Which tests and checks ran.
-   Their observed results.
-   Any remaining limitations or security risks.
