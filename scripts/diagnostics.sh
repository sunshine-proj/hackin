#!/usr/bin/env bash
# Print the state of the platform for troubleshooting, without flags or passwords.
# Usage: scripts/diagnostics.sh [--lab-logs]
#   --lab-logs  also print the output of running labs, which is untrusted
set -uo pipefail
cd "$(dirname "$0")/.."

platform="${COMPOSE_PROJECT_NAME:-hackin}"
labs=(--filter "label=org.hackin.platform=$platform" --filter "label=org.hackin.instance")

setting() { sed -n "s/^$1=//p" .env 2>/dev/null | tail -n 1; }
port="${HACKIN_HTTP_PORT:-$(setting HACKIN_HTTP_PORT)}"
HACKIN_REDACT="${HACKIN_DB_PASSWORD:-$(setting HACKIN_DB_PASSWORD)}"
export HACKIN_REDACT

# Removes flags, the database password, and control characters. The last matter because
# output from labs could otherwise send commands to the terminal that shows it.
clean() {
  LC_ALL=C tr -d '\000-\010\013-\037\177' |
    sed -E 's/HACKIN\{[^}]*\}/HACKIN{redacted}/g' |
    awk '{
      secret = ENVIRON["HACKIN_REDACT"]
      while (secret != "" && (at = index($0, secret)))
        $0 = substr($0, 1, at - 1) "[redacted]" substr($0, at + length(secret))
      print
    }'
}

{
  echo "== Versions"
  docker version --format 'Docker {{.Server.Version}}'
  docker compose version
  echo "== Platform services"
  docker compose ps --all --format '{{.Service}}: {{.Status}}'
  echo "== Health"
  curl --silent --show-error --max-time 10 "http://127.0.0.1:${port:-8480}/api/health"
  echo
  echo "== Labs"
  docker ps --all "${labs[@]}" --format '{{.Names}}: {{.Status}}'
  echo "== Resource use"
  mapfile -t running < <(docker ps --quiet "${labs[@]}"; docker compose ps --quiet)
  if [ ${#running[@]} -gt 0 ]; then
    docker stats --no-stream --format '{{.Name}}: {{.CPUPerc}} CPU, {{.MemUsage}}' "${running[@]}"
  fi
  echo "== Last warnings and errors"
  docker compose logs --no-color --tail 2000 2>&1 |
    grep -E '"level": "(warning|error|critical)"|ERROR|FATAL|ERR' | tail -n 40
  if [ "${1:-}" = "--lab-logs" ]; then
    for container in $(docker ps --all --quiet "${labs[@]}"); do
      echo "== Output of $(docker inspect --format '{{.Name}}' "$container")"
      docker logs --tail 50 "$container" 2>&1
    done
  fi
} 2>&1 | clean
