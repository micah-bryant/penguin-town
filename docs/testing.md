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

GitHub tests each pull request and each push to `main`. A push to `main` goes live if the tests pass.

A change runs only the browser tests it can affect, split over four machines. `scripts/pickTests.ts` decides which. A change to something that every part of the game uses runs them all, and so does a weekly run.

## The mailbox

`mailbox/` is a small Cloudflare Worker that passes the second phone's reply to the first, so that one scan is enough. Without it, players scan a second code.

Cloudflare deploys it from GitHub when that folder changes on `main`. The Worker there is called `penguin-town-mailbox`, with these build settings:

| Setting           | Value                         |
| ----------------- | ----------------------------- |
| Root directory    | `mailbox`                     |
| Build command     | leave empty                   |
| Deploy command    | `npx wrangler@4.177.0 deploy` |
| Build watch paths | `mailbox/*`                   |
| Preview builds    | off                           |

Its address stands in `src/pair/mailboxAddress.ts`. An empty one turns it off.

Wrangler is Cloudflare's tool for deploying. To raise its version, look up the newest on [npm](https://www.npmjs.com/package/wrangler), and change it in Cloudflare's build settings and in the table above.
