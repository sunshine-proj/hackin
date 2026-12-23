#!/usr/bin/env bash
# Start each example application with the restrictions of a lab, and test its ordinary use.
# Everything that this creates is removed again.
# Usage: scripts/check-example-apps.sh [name]...
set -uo pipefail
cd "$(dirname "$0")/.."

check() {
  local directory="example-apps/$1" project="hackin-example-$1" override status
  override=$(mktemp)
  # Checks the same policy as for challenges, and adds what the platform adds.
  challenge-schema/.venv/bin/python - "$directory" >"$override" <<'PYTHON' || return 1
import json
import sys
from pathlib import Path

import yaml
from hackin_challenges.compose import ComposeFile, check_build_contexts, check_no_interpolation

directory = Path(sys.argv[1])
data = yaml.safe_load((directory / "docker-compose.yml").read_text())
check_no_interpolation(data)
compose = ComposeFile.model_validate(data)
check_build_contexts(compose, directory)
limits = {"cap_drop": ["ALL"], "security_opt": ["no-new-privileges:true"], "init": True}
print(json.dumps({
    "services": {
        name: {**limits, "memswap_limit": service.mem_limit}
        for name, service in compose.services.items()
    },
    "networks": {"default": {"internal": True}},
}))
PYTHON
  compose() { docker compose -p "$project" -f "$directory/docker-compose.yml" -f "$override" "$@"; }
  status=0
  if compose up --build --detach --wait; then
    # The service whose image contains check-usage; a database image usually does not.
    local service="" candidate
    for candidate in $(compose config --services); do
      if compose exec -T "$candidate" sh -c 'command -v check-usage' >/dev/null 2>&1; then
        service=$candidate
        break
      fi
    done
    [ -n "$service" ] || { echo "No service contains check-usage" >&2; status=1; }
    # Twice, because a test that changes the application would be of little use.
    for _ in 1 2; do
      [ -z "$service" ] || compose exec -T "$service" check-usage || status=1
    done
  else
    status=1
  fi
  [ "$status" = 0 ] || compose logs
  compose down --volumes --rmi local
  rm -f "$override"
  return "$status"
}

names=("$@")
[ $# -gt 0 ] || names=($(cd example-apps && ls -d */ | tr -d /))
logs=$(mktemp -d)
trap 'rm -rf "$logs"' EXIT
pids=()
for name in "${names[@]}"; do
  check "$name" >"$logs/$name" 2>&1 &
  pids+=($!)
done
failed=0
for i in "${!names[@]}"; do
  if wait "${pids[$i]}"; then
    echo "ok      ${names[$i]}"
  else
    failed=1
    echo "FAILED  ${names[$i]}"
    cat "$logs/${names[$i]}"
  fi
done
exit "$failed"
