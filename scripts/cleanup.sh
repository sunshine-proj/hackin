#!/usr/bin/env bash
# Remove every lab of this platform, whether or not the platform is running.
# Accounts, progress, and the platform's own containers are not touched.
# Usage: scripts/cleanup.sh [--images] [--yes]
#   --images  also remove the images that were built for labs
#   --yes     do not ask for confirmation
set -euo pipefail

images=false
yes=false
for argument in "$@"; do
  case "$argument" in
    --images) images=true ;;
    --yes) yes=true ;;
    *) echo "Usage: $0 [--images] [--yes]" >&2; exit 2 ;;
  esac
done

platform="${COMPOSE_PROJECT_NAME:-hackin}"
# Only resources with both labels: the platform's own proxy has no instance label.
filters=(--filter "label=org.hackin.platform=$platform" --filter "label=org.hackin.instance")

mapfile -t containers < <(docker ps --all --quiet "${filters[@]}")
mapfile -t networks < <(docker network ls --quiet "${filters[@]}")
image_names=()
if "$images"; then
  mapfile -t image_names < <(
    docker images --filter 'reference=hackin-lab/*/*' --format '{{.Repository}}:{{.Tag}}'
  )
fi

echo "Labs of the platform \"$platform\":"
docker ps --all "${filters[@]}" --format '  {{.Names}} ({{.Status}})'
echo "${#containers[@]} containers, ${#networks[@]} networks, ${#image_names[@]} images to remove"
if [ $((${#containers[@]} + ${#networks[@]} + ${#image_names[@]})) -eq 0 ]; then exit 0; fi

if ! "$yes"; then
  read -r -p "Remove them? [y/N] " answer
  case "$answer" in [yY]*) ;; *) echo "Nothing was removed."; exit 1 ;; esac
fi

if [ ${#containers[@]} -gt 0 ]; then
  docker rm --force --volumes "${containers[@]}" >/dev/null
fi
for network in "${networks[@]}"; do
  # Only the lab proxy can still be connected.
  for member in $(docker network inspect --format '{{range $id, $_ := .Containers}}{{$id}} {{end}}' "$network"); do
    docker network disconnect --force "$network" "$member"
  done
  docker network rm "$network" >/dev/null
done
failed=0
for image in "${image_names[@]}"; do
  docker rmi "$image" >/dev/null || failed=1
done
echo "Done."
exit "$failed"
