#!/usr/bin/env bash
# Regenerate the Python lock files after editing a pyproject.toml. Requires uv.
# Pass --upgrade to move to the newest allowed versions.
set -euo pipefail
cd "$(dirname "$0")/.."

export UV_CUSTOM_COMPILE_COMMAND="scripts/lock.sh"
for component in backend challenge-engine challenge-schema; do
  (
    cd "$component"
    options=(--quiet --universal --python-version 3.12 --generate-hashes "$@")
    uv pip compile "${options[@]}" pyproject.toml -o requirements.lock
    uv pip compile "${options[@]}" --extra dev -c requirements.lock pyproject.toml \
      -o requirements-dev.lock
  )
done
