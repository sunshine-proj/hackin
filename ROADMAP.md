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

## Phase 7 --- Foundations for attack and defense pairs

**Goal:** everything that real offensive challenges need is decided and
tested with one complete pair.

The 54 challenges named `*-offensive-*` are placeholders. They contain no
weakness, and points are given for creating files, so they are hidden.
Phases 7--12 replace their content and give each one a defensive partner:
one of the existing defensive challenges, or one of 18 new ones. The tables
in Phase 11 mark those that are not built yet. The Python challenge below
comes in addition. Several offensive challenges can share a partner.

### Definition of a real pair

In addition to the definition of done, an offensive challenge:

-   runs an application with a real weakness, built from its own files;
-   gives flags that can only be reached by using that weakness, and no
    points for creating files;
-   differs from the other two of its technology and level in what the
    player has to do;
-   has a solution in `tests/e2e/solutions.py` that performs the attack.

Its defensive partner:

-   contains the same kind of weakness;
-   checks that the attack fails and that ordinary use still works;
-   rejects at least one incomplete repair in the end-to-end test.

### Decisions

-   [x] **Decide** how challenges share an example application. Each one must
    be self-contained, and builds cannot use files outside its directory.
    *Copied from `example-apps/` (ADR 0016).*
-   [x] **Decide** how to teach gaining rights on Linux. Labs run as one
    ordinary user, and `no-new-privileges` turns off `sudo` and
    set-user-ID programs. The security rules must not be weakened for this.
    *Rights of a second service (ADR 0017).*
-   [x] **Decide** what to do with topics that overlap, such as the three
    PostgreSQL challenges about row security: keep all three with separate
    tasks, or merge them. *All are kept, with separate tasks (ADR 0018).*

### Example applications

Small, fictional, and made for this purpose. `example-apps/` contains a sound
version of each, with a test of its ordinary use. Later phases add the
weaknesses to copies inside the challenges: one to use for the attack, and
one to repair for the defense.

-   [x] **File server** (Linux): accounts, scripts, jobs, and logs of a small
    office.
-   [x] **Tea shop** (PHP): catalog, sign-in, orders, and pictures.
-   [x] **Front proxy** (nginx): stands in front of a public website, a test
    website, and an internal service.
-   [x] **City archive** (Apache): public pages, an office area, and uploads.
-   [x] **Shop database** (PostgreSQL): several shops, departments, and roles.
-   [x] **Parcel API** (Node.js): customers, orders, tokens, and payments.

The help desk of `intermediate-python-input-001` already exists and is used
again for the first pair.

### Tasks

-   [x] Hide the 54 placeholders.
-   [x] Reject published challenges without content of their own, or with
    points for creating files.
-   [x] Add the learning path "Attack, then defend" with the two existing
    pairs.
-   [x] Build `intermediate-python-safe-input-001`, the defensive partner of
    `intermediate-python-input-001`. The player repairs the source code of
    the help desk: the notes reader, the greeting, and the calculator.
-   [x] Add this pair to the path "Attack, then defend".
-   [x] Compare each existing defensive challenge that the tables reuse with
    its offensive partners. Where the weakness differs too much, extend the
    challenge or plan a new one. *Four offensive tasks were changed to fit
    their partners. No defensive challenge needs a change.*
-   [x] Make sure that new nginx, Apache, and PostgreSQL labs start. *The
    example applications replace the Compose files of the placeholders, of
    which 18 still do not start.*
-   [x] Describe the definition of a real pair in
    `docs/challenge-authoring.md`.
-   [x] Add a security review for weak example applications to the checklist
    in `SKILLS.md`: isolation, limits, and made-up data only.

**Exit criteria:** the Python pair is published and passes the end-to-end
test, the three decisions are recorded, and every example application starts
with the restrictions of a lab and passes a test of its ordinary use.

## Phase 8 --- Defensive challenges for beginners

**Goal:** every offensive beginner challenge of Phase 11 has a defensive
partner.

### Tasks

-   [x] Linux: `beginner-linux-secret-storage-001` and
    `beginner-linux-service-exposure-001`.
-   [x] nginx: `beginner-nginx-virtual-hosts-001` and
    `beginner-nginx-response-headers-001`.
-   [x] PHP: `beginner-php-output-escaping-001` and
    `beginner-php-form-validation-001`.
-   [x] Node.js: `beginner-nodejs-debug-endpoints-001` and
    `beginner-nodejs-response-fields-001`.
-   [x] Add the learning path "Everyday leaks" with these eight.

**Exit criteria:** the eight new challenges are published and pass the
end-to-end test.

## Phase 9 --- Defensive challenges, intermediate

**Goal:** as in Phase 8, for the intermediate level.

### Tasks

-   [x] nginx: `intermediate-nginx-route-rules-001`.
-   [x] Apache: `intermediate-apache-virtual-hosts-001`.
-   [x] PHP: `intermediate-php-safe-input-001`.
-   [x] PostgreSQL: `intermediate-postgresql-schema-rights-001`.
-   [x] Add the learning path "Clear boundaries" with these four.

**Exit criteria:** as in Phase 8, for these four.

## Phase 10 --- Defensive challenges, advanced

**Goal:** as in Phase 8, for the advanced level.

### Tasks

-   [x] Linux: `advanced-linux-detection-rules-001`.
-   [x] nginx: `advanced-nginx-upstream-tls-001`.
-   [x] nginx: `advanced-nginx-proxy-isolation-001`.
-   [x] Apache: `advanced-apache-rewrite-rules-001`.
-   [x] PHP: `advanced-php-dynamic-code-001`.
-   [x] Node.js: `advanced-nodejs-signed-state-001`.
-   [x] Add the learning path "No blind trust" with these six.

**Exit criteria:** as in Phase 8, for these six.

## Phase 11 --- Offensive challenges

**Status: in progress.** All three levels are written and published. The
"For all levels" items below are still open. Phases 8--10 do
not depend on this one, but Phase 12 does.

**Goal:** every offensive challenge is real, and forms a pair with its
defensive partner, as defined in Phase 7.

Each task covers the three challenges `001`, `002`, and `003` of one
technology. A challenge can be published as soon as it is finished, and does
not have to wait for the others.

### Beginner

The IDs begin with `beginner-offensive-`.

| Offensive challenge | What the player does                                      | Example application | Defensive partner                              |
| ------------------- | --------------------------------------------------------- | ------------------- | ---------------------------------------------- |
| `linux-001`         | Find a password that was left in readable files           | File server         | `beginner-linux-permissions-001`               |
| `linux-002`         | Find secrets in the shell's environment and history       | File server         | `beginner-linux-secret-storage-001`            |
| `linux-003`         | Find a secret and a forgotten service in the process list | File server         | `beginner-linux-service-exposure-001`          |
| `nginx-001`         | Find files that were never meant for visitors             | Front proxy         | `beginner-nginx-private-files-001`             |
| `nginx-002`         | Find a test website behind a second host name             | Front proxy         | `beginner-nginx-virtual-hosts-001`             |
| `nginx-003`         | Follow internal details in response headers               | Front proxy         | `beginner-nginx-response-headers-001`          |
| `apache-001`        | Learn about the server from its answers and status page   | City archive        | `beginner-apache-tidy-server-001`              |
| `apache-002`        | Find a draft through directory listings                   | City archive        | `beginner-apache-tidy-server-001`              |
| `apache-003`        | Find a method that the server should not accept           | City archive        | `intermediate-apache-access-rules-001`         |
| `php-001`           | Find input that a page repeats without escaping it        | Tea shop            | `beginner-php-output-escaping-001`             |
| `php-002`           | Change values that a form only hides                      | Tea shop            | `beginner-php-form-validation-001`             |
| `php-003`           | Learn internal paths and settings from error messages     | Tea shop            | `beginner-php-production-settings-001`         |
| `postgresql-001`    | Sign in where no password is asked for                    | Shop database       | `intermediate-postgresql-connection-rules-001` |
| `postgresql-002`    | Find a forgotten table through the catalog                | Shop database       | `beginner-postgresql-roles-001`                |
| `postgresql-003`    | Find a role with more rights than its work needs          | Shop database       | `beginner-postgresql-roles-001`                |
| `nodejs-001`        | Find a debugging endpoint                                 | Parcel API          | `beginner-nodejs-debug-endpoints-001`          |
| `nodejs-002`        | Find an old version of the API that is still served       | Parcel API          | `beginner-nodejs-debug-endpoints-001`          |
| `nodejs-003`        | Find private fields in ordinary answers                   | Parcel API          | `beginner-nodejs-response-fields-001`          |

-   [x] Linux
-   [x] nginx
-   [x] Apache
-   [x] PHP
-   [x] PostgreSQL
-   [x] Node.js

### Intermediate

The IDs begin with `intermediate-offensive-`.

| Offensive challenge | What the player does                                      | Example application | Defensive partner                                 |
| ------------------- | --------------------------------------------------------- | ------------------- | ------------------------------------------------- |
| `linux-001`         | Find accounts and groups with unexpected rights           | File server         | `intermediate-linux-account-audit-001`            |
| `linux-002`         | Use a rule that allows more than intended                 | File server         | `intermediate-linux-account-audit-001`            |
| `linux-003`         | Use a scheduled job whose program others can change       | File server         | `intermediate-linux-account-audit-001`            |
| `nginx-001`         | Reach a page that a location rule fails to cover          | Front proxy         | `intermediate-nginx-route-rules-001`              |
| `nginx-002`         | Get a page from the cache that was made for somebody else | Front proxy         | `advanced-nginx-trust-boundaries-001`             |
| `nginx-003`         | Guess a short code, because nobody counts attempts        | Front proxy         | `intermediate-nginx-headers-and-limits-001`       |
| `apache-001`        | Reach an area that only its missing link protects         | City archive        | `intermediate-apache-access-rules-001`            |
| `apache-002`        | Reach an internal website through its host name           | City archive        | `intermediate-apache-virtual-hosts-001`           |
| `apache-003`        | Use rules that were combined in the wrong way             | City archive        | `advanced-apache-side-doors-001`                  |
| `php-001`           | Make a page open a file that it should not                | Tea shop            | `intermediate-php-safe-input-001`                 |
| `php-002`           | Take over a session that survives the sign-in             | Tea shop            | `advanced-php-members-area-001`                   |
| `php-003`           | Upload a file that is more than a picture                 | Tea shop            | `advanced-php-members-area-001`                   |
| `postgresql-001`    | Use the account of somebody who has left                  | Shop database       | `beginner-postgresql-roles-001`                   |
| `postgresql-002`    | Use a function that everybody may call                    | Shop database       | `advanced-postgresql-row-security-001`            |
| `postgresql-003`    | Reach a table in a schema of another department           | Shop database       | `intermediate-postgresql-schema-rights-001`       |
| `nodejs-001`        | Open objects and functions of other users                 | Parcel API          | `intermediate-nodejs-authorization-001`           |
| `nodejs-002`        | Get a token accepted that the service never issued        | Parcel API          | `advanced-nodejs-distrustful-service-001`         |
| `nodejs-003`        | Make a valid message count twice                          | Parcel API          | `advanced-nodejs-distrustful-service-001`         |

-   [x] Linux
-   [x] nginx
-   [x] Apache
-   [x] PHP
-   [x] PostgreSQL
-   [x] Node.js

### Advanced

The IDs begin with `advanced-offensive-`.

| Offensive challenge | What the player does                                           | Example application | Defensive partner                          |
| ------------------- | -------------------------------------------------------------- | ------------------- | ------------------------------------------ |
| `linux-001`         | Reconstruct what an intruder did, from logs and files          | File server         | `advanced-linux-incident-response-001`     |
| `linux-002`         | Trace every way back in that an intruder left                  | File server         | `advanced-linux-incident-response-001`     |
| `linux-003`         | Explain a suspicious process from recorded evidence            | File server         | `advanced-linux-detection-rules-001`       |
| `nginx-001`         | Use an address that the proxy believes too easily              | Front proxy         | `advanced-nginx-trust-boundaries-001`      |
| `nginx-002`         | Take the place of a backend whose certificate nobody checks    | Front proxy         | `advanced-nginx-upstream-tls-001`          |
| `nginx-003`         | Reach an internal service through the proxy                    | Front proxy         | `advanced-nginx-proxy-isolation-001`       |
| `apache-001`        | Reach protected files at a second address                      | City archive        | `advanced-apache-side-doors-001`           |
| `apache-002`        | Reach protected files through a rewrite rule                   | City archive        | `advanced-apache-rewrite-rules-001`        |
| `apache-003`        | Get in with a certificate that should not count                | City archive        | `advanced-apache-side-doors-001`           |
| `php-001`           | Combine a weak session with a page that trusts it              | Tea shop            | `advanced-php-members-area-001`            |
| `php-002`           | Change the application through data that it turns into objects | Tea shop            | `advanced-php-members-area-001`            |
| `php-003`           | Use a class or function name that comes from the visitor       | Tea shop            | `advanced-php-dynamic-code-001`            |
| `postgresql-001`    | Find rows that a policy fails to cover                         | Shop database       | `advanced-postgresql-row-security-001`     |
| `postgresql-002`    | Get around a policy through a view                             | Shop database       | `advanced-postgresql-row-security-001`     |
| `postgresql-003`    | Misuse a function that runs with its owner's rights            | Shop database       | `advanced-postgresql-row-security-001`     |
| `nodejs-001`        | Combine several small weaknesses into one attack               | Parcel API          | `advanced-nodejs-distrustful-service-001`  |
| `nodejs-002`        | Spend the same amount twice by being fast                      | Parcel API          | `advanced-nodejs-distrustful-service-001`  |
| `nodejs-003`        | Change state that the service leaves with the client           | Parcel API          | `advanced-nodejs-signed-state-001`         |

-   [x] Linux
-   [x] nginx
-   [x] Apache
-   [x] PHP
-   [x] PostgreSQL
-   [x] Node.js

### For all levels

-   [ ] Extend the path "Attack, then defend" with each finished pair.
-   [ ] Keep the advanced `linux-003` to recorded evidence. Exploiting the
    kernel stays out of scope until labs can run in virtual machines
    (Phase 6, Future).

**Exit criteria:** all 54 meet the definition of a real pair, are published,
and pass the end-to-end test.

## Phase 12 --- Release of the pairs

**Goal:** all pairs work together as one course.

### Tasks

-   [ ] Replace the three paths of offensive skills with paths that alternate
    between attack and defense.
-   [ ] Link each challenge page to its partner.
-   [ ] Play every published challenge in CI within its time limit. Divide the
    end-to-end test into parallel jobs if necessary.
-   [ ] Have people who did not write them play each level, and correct times,
    points, and hints.
-   [ ] Repeat the security review for all new applications.
-   [ ] Update the number of challenges and the description in the README.

**Exit criteria:** no placeholder is left, every published offensive
challenge has a published defensive partner, and CI plays all of them.

## Phase 13 --- The game: 30 levels

**Status: in progress.** All 30 levels are published in the locked path
"The game". Level 15 is the only new challenge; the others reuse Phase 11
and earlier challenges.

**Goal:** a game of 30 levels, from the easiest to the hardest. Each level
opens only after the player completes the one before it. The levels combine
the technologies of the platform: Linux, nginx, Apache, PHP, Node.js, Python,
MySQL, and PostgreSQL.

### Levels are existing challenges

Levels reuse published challenges, each with its own scenario, guide, and
hints (ADR 0020). A new challenge is built only where no published one teaches
the topic of a level, as for Python and MySQL in level 10. Levels keep their
own points.

Locking applies to a challenge everywhere: in the catalog, and in the other
paths that list it. A player who has not reached a level cannot start it from
anywhere.

### Definition of a level

In addition to the definition of done, a level:

-   is a published challenge with a scenario, a guide, and a hint for every
    flag objective;
-   is a level of no other locked path;
-   is about as hard as the level before it, or harder, and needs only what
    earlier levels taught, or what its guide explains;
-   has a solution in `tests/e2e/solutions.py`.

A new challenge for a level also uses made-up data only, runs with the
restrictions of a lab, and follows the rules for weak applications in
`SKILLS.md`.

### Decisions

-   [x] **Decide** how levels open in order. *A locked learning path,
    enforced on the server (ADR 0019).*
-   [x] **Decide** whether levels are new challenges or reuse existing ones.
    *Reuse published challenges, and build new ones only for gaps
    (ADR 0020).*
-   [x] **Decide** how to add MySQL and Python. *The example application
    `booking-service`, in Python with a MySQL database (ADR 0020).*

### Levels

The order is in the path `the-game` in `challenges/paths.yml`. Levels 21--30
have about the same difficulty, so they alternate technologies and end with
the attack that combines several weaknesses.

#### Beginner

| Level | Challenge                           | Technologies  | What the player learns                                   |
| ----- | ----------------------------------- | ------------- | -------------------------------------------------------- |
| 01    | `beginner-welcome-001`              | HTTP          | How Hackin works: page source, headers, and robots.txt   |
| 02    | `beginner-linux-filesystem-001`     | Linux         | Move around files, hidden files, owners, and permissions |
| 03    | `beginner-offensive-linux-001`      | Linux         | Find a password that was left in readable files          |
| 04    | `beginner-offensive-nginx-003`      | nginx         | Follow internal details in response headers              |
| 05    | `beginner-offensive-apache-002`     | Apache        | Find a draft through directory listings                  |
| 06    | `beginner-offensive-php-002`        | PHP           | Change values that a form only hides                     |
| 07    | `beginner-offensive-nodejs-003`     | Node.js       | Find private fields in ordinary API answers              |
| 08    | `beginner-sql-injection-001`        | PHP, MariaDB  | Get past a sign-in that builds SQL from its input        |
| 09    | `beginner-offensive-postgresql-001` | PostgreSQL    | Sign in where no password is asked for                   |
| 10    | `beginner-python-debug-pages-001`   | Python, MySQL | Learn internal details from the debug pages of a website |

Level 10 is new. It is built from `booking-service`, and its debug pages
show source lines, local variables, and settings, but cannot run code.

#### Intermediate

| Level | Challenge                                  | Technologies  | What the player learns                              |
| ----- | ------------------------------------------ | ------------- | --------------------------------------------------- |
| 11    | `intermediate-offensive-linux-003`         | Linux         | Use a scheduled job whose program others can change |
| 12    | `intermediate-offensive-nginx-001`         | nginx         | Reach a page that a location rule fails to cover    |
| 13    | `intermediate-offensive-php-001`           | PHP           | Make a page open a file that it should not          |
| 14    | `intermediate-offensive-nodejs-001`        | Node.js       | Open objects and functions of other users           |
| 15    | `intermediate-python-search-injection-001` | Python, MySQL | Read other tables through a search that builds SQL  |
| 16    | `intermediate-offensive-php-002`           | PHP           | Take over a session that survives the sign-in       |
| 17    | `intermediate-offensive-nginx-003`         | nginx         | Guess a short code, because nobody counts attempts  |
| 18    | `intermediate-offensive-postgresql-002`    | PostgreSQL    | Use a function that everybody may call              |
| 19    | `intermediate-python-input-001`            | Python        | Get past input filters of a help desk               |
| 20    | `intermediate-offensive-apache-002`        | Apache        | Reach an internal website through its host name     |

#### Advanced

| Level | Challenge                           | Technologies | What the player learns                                    |
| ----- | ----------------------------------- | ------------ | --------------------------------------------------------- |
| 21    | `advanced-offensive-nginx-001`      | nginx        | Use an address that the proxy believes too easily         |
| 22    | `advanced-offensive-apache-001`     | Apache       | Reach protected files at a second address                 |
| 23    | `advanced-offensive-postgresql-001` | PostgreSQL   | Find rows that a row policy fails to cover                |
| 24    | `advanced-offensive-php-002`        | PHP          | Change the application through data it turns into objects |
| 25    | `advanced-offensive-nodejs-003`     | Node.js      | Change state that the service leaves with the client      |
| 26    | `advanced-offensive-postgresql-003` | PostgreSQL   | Misuse a function that runs with its owner's rights       |
| 27    | `advanced-offensive-linux-001`      | Linux        | Reconstruct what an intruder did, from logs and files     |
| 28    | `advanced-offensive-nodejs-002`     | Node.js      | Spend the same amount twice by being fast                 |
| 29    | `advanced-offensive-nginx-003`      | nginx        | Reach an internal service through the proxy               |
| 30    | `advanced-offensive-nodejs-001`     | Node.js      | Combine several small weaknesses into one attack          |

### Tasks

-   [x] Level locking: `locked: true` for learning paths, enforced by the
    API, shown in the catalog, the paths, and the challenge page (ADR 0019).
-   [x] Make the two open decisions.
-   [x] Build the example application `booking-service` for Python and
    MySQL, with a test of its ordinary use.
-   [x] Levels 01--10. *Nine existing challenges, and the new
    `beginner-python-debug-pages-001`.*
-   [x] Levels 11--20. *Level 15 is a new challenge, built from
    `booking-service`. The others reuse published challenges.*
-   [x] Levels 21--30. *All reuse published challenges.*
-   [ ] Add the locked path "The game" to `challenges/paths.yml` as levels are
    published. *Done for levels 01--30.*
-   [x] Make the end-to-end test play the levels of a locked path in order.
-   [ ] Have people who did not write them play the game, and correct
    the order, times, points, and hints.
-   [ ] Do the security review for every new application.
-   [x] Describe the game in the README.

**Exit criteria:** the 30 levels are published in the locked path "The game",
each opens only after the one before it, and CI plays all of them in order.
