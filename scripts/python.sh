#!/usr/bin/env bash
# Lint and check the formatting of the Blender scripts. Pass --fix to correct what can be corrected.
set -euo pipefail
cd "$(dirname "$0")/.."

mount=ro
check=(--no-cache)
format=(--no-cache --check)
if [ "${1:-}" = --fix ]; then
  mount=rw
  check+=(--fix)
  format=(--no-cache)
fi

ruff() {
  docker run --rm --network none --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges \
    -v "$PWD:/io:$mount" -w /io ghcr.io/astral-sh/ruff:0.17.8 "$@"
}
ruff format "${format[@]}" blender
ruff check "${check[@]}" blender
