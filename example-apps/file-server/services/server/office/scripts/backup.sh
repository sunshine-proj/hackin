#!/bin/sh
# Save the projects: backup.sh TARGET
set -eu
tar -cf "$1" -C "$(dirname "$0")/.." projects
