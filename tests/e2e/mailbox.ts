import type { BrowserContext } from "@playwright/test"
import worker, { Meeting } from "../../mailbox/worker"
import { MAILBOX } from "../../src/pair/mailboxAddress"

/** The real mailbox's code, in place of the one on the internet, which the tests can't reach. */
export function createMailbox() {
  const meetings = new Map<string, Meeting>()
  const env = {
    MEETINGS: {
      idFromName: (name: string) => name,
      get(id: unknown) {
        const name = String(id)
        if (!meetings.has(name)) meetings.set(name, new Meeting())
        return meetings.get(name)!
      },
    },
  }
  /** Every request, in order. */
  const asked: { method: string; url: string }[] = []
  return {
    asked,
    /** Answers these pages' requests to the mailbox. */
    serve: (context: BrowserContext) =>
      context.route(`${MAILBOX}/**`, async (route) => {
        const asking = route.request()
        asked.push({ method: asking.method(), url: asking.url() })
        // It only answers the game's own site, and here the game is at another address.
        const headers = { origin: "https://micah-bryant.github.io" }
        const gone = new AbortController()
        asking.response().then(
          (response) => response ?? gone.abort(), // the page has stopped asking
          () => gone.abort(),
        )
        const init = { method: asking.method(), headers, body: asking.postData(), signal: gone.signal }
        const request = new Request(asking.url(), init)
        const answer = await worker.fetch(request, env)
        const allowed = { ...Object.fromEntries(answer.headers), "access-control-allow-origin": "*" }
        await route.fulfill({ status: answer.status, headers: allowed, body: await answer.text() }).catch(() => {}) // the page has stopped asking, or is closed
      }),
  }
}

/** A network on which the mailbox never answers. */
export const loseMailbox = (context: BrowserContext) => context.route(`${MAILBOX}/**`, () => {})
