#!/usr/bin/env bash
# Install the development dependencies for every component, in parallel.
set -euo pipefail
cd "$(dirname "$0")/.."

setup_python() {
  cd "$1"
  python3 -m venv .venv
  .venv/bin/pip install --quiet --require-hashes -r requirements-dev.lock
  .venv/bin/pip install --quiet --no-deps -e .
}

pids=()
(setup_python backend) & pids+=($!)
(setup_python challenge-schema) & pids+=($!)
(setup_python challenge-engine) & pids+=($!)
(cd frontend && npm ci --ignore-scripts) & pids+=($!)
for pid in "${pids[@]}"; do wait "$pid"; done
