#!/usr/bin/env bash
# Everything GitHub checks, in one go: the Blender scripts, then the game. Takes browser tests to run, or runs them all.
set -euo pipefail
cd "$(dirname "$0")/.."
scripts/python.sh
exec scripts/box.sh scripts/check.sh "$@"
