#!/usr/bin/env bash
# Export or import challenge packs. Run scripts/setup.sh first.
# Usage: scripts/challenge-packs.sh export PACK.zip [CHALLENGE_ID ...]
#        scripts/challenge-packs.sh import PACK.zip
set -euo pipefail
exec "$(dirname "$0")/../challenge-schema/.venv/bin/python" -m hackin_challenges.packs \
  --directory "$(dirname "$0")/../challenges" "$@"
