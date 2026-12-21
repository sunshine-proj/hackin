#!/usr/bin/env bash
# Validate challenge definitions without Docker. Run scripts/setup.sh first.
# Usage: scripts/validate-challenges.sh [directory]
set -euo pipefail
exec "$(dirname "$0")/../challenge-schema/.venv/bin/python" -m hackin_challenges \
  "${1:-$(dirname "$0")/../challenges}"
