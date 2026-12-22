#!/usr/bin/env bash
# Full check, to run inside the container: the quick steps side by side, then browser tests on that build.
# With --quick it stops before the browser tests, which GitHub runs on several machines at once.
set -uo pipefail
quick=false
if [ "${1:-}" = --quick ]; then
  quick=true
  shift
fi
steps="lint format:check typecheck:python test build" # build also checks the TypeScript types
logs=$(mktemp -d)
for step in $steps; do
  (npm run --silent "$step" >"$logs/$step" 2>&1; echo $? >"$logs/$step.code") &
done
wait
failed=0
for step in $steps; do
  code=$(cat "$logs/$step.code")
  echo "== $step (exit $code)"
  tail -n 40 "$logs/$step"
  [ "$code" = 0 ] || failed=1
done
[ "$failed" = 0 ] || exit 1
[ "$quick" = false ] || exit 0
echo "== e2e"
npx playwright test "$@" # on the build made above
