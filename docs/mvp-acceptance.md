# MVP acceptance

Evidence for the acceptance criteria in `PRD.md` section 13, checked on
2026-12-21 with a clean copy of the repository on Linux with Docker 29.
"E2E" is `tests/e2e/play_challenges.py`, which CI also runs.

| #   | Criterion                                             | Evidence                                                                                      |
| --- | ----------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| 1   | Start from a clean checkout with documented commands  | The README's commands, run in a clean copy; CI does the same                                   |
| 2   | Authenticate locally                                  | E2E; `backend/tests/test_auth.py`                                                             |
| 3   | The catalog shows the five initial challenges         | E2E; `challenge-schema/tests/test_pack.py`                                                    |
| 4   | Validate a manifest without starting Docker           | `scripts/validate-challenges.sh`                                                              |
| 5   | Start a challenge and see its state and address       | E2E; tried in Chromium and Firefox                                                            |
| 6   | Services are exposed only through approved routes     | `challenge-engine/tests/test_docker.py`; `tests/test_platform_compose.py`                     |
| 7   | A correct flag awards the configured points           | E2E, for every objective                                                                      |
| 8   | Incorrect flags award nothing                         | E2E; `backend/tests/test_play.py`                                                             |
| 9   | Repeated flags award points once                      | `test_play.py`; eight simultaneous submissions on a running platform                          |
| 10  | Progress persists after a restart                     | Scores compared before and after `docker compose down` and `up`                               |
| 11  | Stop and reset an instance                            | E2E, for every challenge                                                                      |
| 12  | Expired and failed instances are cleaned up           | `test_instances.py`, `test_docker.py`; tried with an expired lab, killed labs, and killed services |
| 13  | Labs cannot reach the database or the Docker socket   | E2E; `test_docker.py`                                                                         |
| 14  | Tests cover schema, authorization, scoring, and cleanup | `scripts/check.sh` and `scripts/check.sh docker`                                              |
| 15  | The README covers installation, operation, authoring, and security | `README.md`                                                                                   |

## Performance

Measured on one development workstation. These are not guarantees for other
hardware.

| Target in PRD section 9                       | Measured                                                             |
| --------------------------------------------- | -------------------------------------------------------------------- |
| Catalog of 100 challenges within 500 ms       | 11 ms median, 13 ms slowest of 40 requests, with 106 challenges      |
| Typical challenge provisioned within 60 s     | 4 to 33 s, including building images, with base images downloaded    |

## Accessibility

An axe-core scan of every page found no violations of WCAG 2.1 A and AA in
the light and dark themes. Signing in, choosing a challenge, and starting its
lab work with the keyboard alone, and Shift+Tab leaves the terminal. No test
with a screen reader or with users has been done.
