# Penguin Tycoon

A small browser game: build a snowy penguin island however you like.

**Play:** https://micah-bryant.github.io/penguin-tycoon/

## Development

Everything runs in a container, so Docker is the only requirement.

```bash
scripts/box.sh --net npm ci                        # install packages
scripts/box.sh --port 5173 npm run dev -- --host   # play at http://localhost:5173/penguin-tycoon/
scripts/box.sh scripts/check.sh                    # lint, unit tests, build, browser tests
```

Add `?stats` to the address to see frame rate and draw calls.
