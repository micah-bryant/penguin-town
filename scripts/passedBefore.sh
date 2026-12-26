#!/usr/bin/env bash
# Prints the number of a run on GitHub that has passed every test on exactly the files committed here. Fails if there is
# none, or if GitHub gives no clear answer, so that the tests run. Only runs started by hand count: they run every
# browser test, unless they were asked for none, which shows in their list of jobs.
set -euo pipefail
cd "$(dirname "$0")/.."
TREE=$(git rev-parse "HEAD^{tree}")
export TREE
actions="repos/$GITHUB_REPOSITORY/actions"
runs=$(gh api "$actions/workflows/deploy.yml/runs?event=workflow_dispatch&status=success&per_page=100" --jq '
  .workflow_runs[] | select(.head_commit.tree_id == env.TREE and .event == "workflow_dispatch"
    and .conclusion == "success" and .head_repository.full_name == env.GITHUB_REPOSITORY) | .id')
for run in $runs; do
  passed=$(gh api "$actions/runs/$run/jobs?per_page=100" --jq '
    [.jobs[] | select(.name | startswith("e2e")) | .conclusion] | length > 0 and all(. == "success")')
  if [ "$passed" = true ]; then
    echo "$run"
    exit 0
  fi
done
exit 1
