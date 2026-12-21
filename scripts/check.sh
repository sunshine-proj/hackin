#!/usr/bin/env bash
# Run formatting, lint, type, and unit test checks. Only "docker" starts containers,
# and it runs only when named; it removes what it creates.
# Usage: scripts/check.sh [backend|challenge-engine|challenge-schema|docker|frontend|platform]...
set -uo pipefail
cd "$(dirname "$0")/.."

check_python() (
  set -e
  cd "$1"
  .venv/bin/ruff format --check .
  .venv/bin/ruff check .
  .venv/bin/mypy .
  .venv/bin/pytest -q
)

check_frontend() (
  set -e
  cd frontend
  npm run --silent lint
  npm run --silent typecheck
  npm run --silent test
  npm run --silent build
)

check() {
  case "$1" in
    backend | challenge-engine) check_python "$1" ;;
    challenge-schema) check_python "$1" && scripts/validate-challenges.sh ;;
    docker) cd challenge-engine && .venv/bin/pytest -q -m docker ;;
    frontend) check_frontend ;;
    platform) python3 -m unittest discover -s tests ;;
    *) echo "Unknown component: $1" >&2; return 2 ;;
  esac
}

components=("$@")
[ $# -gt 0 ] || components=(backend challenge-engine challenge-schema frontend platform)
logs=$(mktemp -d)
trap 'rm -rf "$logs"' EXIT

pids=()
for i in "${!components[@]}"; do
  check "${components[$i]}" >"$logs/$i" 2>&1 &
  pids+=($!)
done

failed=0
for i in "${!components[@]}"; do
  if wait "${pids[$i]}"; then result=passed; else result=FAILED; failed=1; fi
  echo "== ${components[$i]}: $result"
  cat "$logs/$i"
done
exit "$failed"
