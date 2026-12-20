#!/usr/bin/env bash
# Full local check: lint, unit tests and build side by side, then browser tests on that build.
set -uo pipefail
logs=$(mktemp -d)
for step in lint test build; do
  (npm run --silent "$step" >"$logs/$step" 2>&1; echo $? >"$logs/$step.code") &
done
wait
failed=0
for step in lint test build; do
  code=$(cat "$logs/$step.code")
  echo "== $step (exit $code)"
  tail -n 40 "$logs/$step"
  [ "$code" = 0 ] || failed=1
done
[ "$failed" = 0 ] || exit 1
echo "== e2e"
npx playwright test "$@"
