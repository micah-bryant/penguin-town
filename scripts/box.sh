#!/usr/bin/env bash
# Run a command for this project inside the test container.
#   scripts/box.sh npm test              offline (default)
#   scripts/box.sh --net npm ci          with network, for installs
#   scripts/box.sh --port 5173 npm run dev -- --host
#   scripts/box.sh --phone npm run phone  offline, with about as many processor cores and as much memory as a phone
#   BASE_URL=https://micah-bryant.github.io/penguin-town/ scripts/box.sh --net npx playwright test   against the live site
set -euo pipefail
cd "$(dirname "$0")/.."

IMAGE=mcr.microsoft.com/playwright:v1.66.1 # keep in step with @playwright/test
# Each set of packages has a volume of its own, so that a branch with others neither changes nor uses these.
VOLUME=penguin-town-node-modules-$(sha256sum package-lock.json | cut -c1-12)

# Offline means a network of its own with no way out, and none to this computer either. Unlike no network at all,
# it gives the container an address, so that two pages in a test can connect directly, as two phones do on Wi-Fi.
OFFLINE=penguin-town-offline
net=()
memory=3g
cpus=$(nproc 2>/dev/null || echo 2)
[ "$cpus" -le 14 ] || cpus=14
if [ "${1:-}" = --phone ]; then
  memory=2g
  [ "$cpus" -le 4 ] || cpus=4
  shift
fi
case "${1:-}" in
  --net) net=(--network bridge); shift ;;
  --port) net=(-p "127.0.0.1:$2:$2"); shift 2 ;;
  *)
    docker network inspect "$OFFLINE" >/dev/null 2>&1 ||
      docker network create --internal --opt com.docker.network.bridge.inhibit_ipv4=true "$OFFLINE" >/dev/null
    if [ "$(docker network inspect -f '{{.Internal}}' "$OFFLINE")" != true ]; then
      echo "The network $OFFLINE has a way out. Remove it, and it is made again without one." >&2
      exit 1
    fi
    net=(--network "$OFFLINE")
    ;;
esac

mkdir -p node_modules # mount point; packages themselves stay in the volume
if ! docker volume inspect "$VOLUME" >/dev/null 2>&1; then
  # A new volume belongs to root. If handing it over fails, remove it so the next run retries.
  trap 'docker volume rm "$VOLUME" >/dev/null 2>&1' EXIT
  docker volume create "$VOLUME" >/dev/null
  docker run --rm --network none --cap-drop ALL --cap-add CHOWN \
    -v "$VOLUME:/v" "$IMAGE" chown "$(id -u):$(id -g)" /v
  trap - EXIT
  [ "$*" = "npm ci" ] || echo "These packages aren't installed yet: run scripts/box.sh --net npm ci first." >&2
fi

exec docker run --rm --init "${net[@]}" \
  --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges \
  --memory "$memory" --cpus "$cpus" --pids-limit 1024 --shm-size 1g \
  -e HOME=/tmp -e CI="${CI:-}" -e BASE_URL \
  -v "$PWD:/work" -v "$VOLUME:/work/node_modules" -w /work \
  "$IMAGE" "$@"
