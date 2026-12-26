# Tests, speed and releases

## Commands

```bash
scripts/check-all.sh                     # lint, format, types, unit tests, build, browser tests
scripts/box.sh npm run format            # format the TypeScript
scripts/python.sh --fix                  # lint and format the Blender scripts
scripts/box.sh --phone npm run phone     # measure speed as on an ordinary phone
```

## Speed

- Add `?stats` to the address to see frame rate and draw calls.
- The phone check runs the built game with a slower processor, a slow mobile network and less memory. It prints how long the start takes and how much each picture costs, next to healthy numbers.
- A container has no graphics chip, so only a real phone shows how smooth the game is.

## Releases

GitHub tests each pull request and each push to `main`, in two steps:

1. Fast: format, lint, types and build. Nothing else starts until these pass.
2. Slow, side by side: the unit tests, and the browser tests split over six machines.

A push to `main` goes live if all of it passes.

A change runs only the browser tests it can affect. `scripts/pickTests.ts` decides which. A change to something that every part of the game uses runs them all, and so does a weekly run.

To test a branch before it is merged, start the workflow by hand on it. That runs every test, or with `browser: none` everything but the browser tests. If a run with every test has passed, a push to `main` of exactly the same files doesn't repeat the browser tests.
