// The mailbox: where the reply of the phone that was invited meets the phone that invited it, so that one scan is
// enough. It runs at Cloudflare. It stores and notes nothing, and can't read what it passes on: the reply is locked with
// a key that only the two phones have, and its name is made from the same secret (see src/pair/mailbox.ts).

const GAME = "https://micah-bryant.github.io"
/** How long a request waits for the other phone. After that, the phone asks again. */
const PATIENCE_MS = 25_000
const MOST_LETTERS = 1000

/** 200: handed over. 204: the other phone hasn't come yet. 409: another phone is already waiting to hand over a reply. */
const answer = (status: number, body: string | null = null) =>
  new Response(body, { status, headers: { "access-control-allow-origin": GAME, "cache-control": "no-store" } })

/** The part of Cloudflare's own types that is used here. */
interface Env {
  MEETINGS: {
    idFromName(name: string): unknown
    get(id: unknown): { fetch(request: Request, init: RequestInit): Promise<Response> }
  }
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    if (request.headers.get("origin") !== GAME) return answer(403)
    if (request.method !== "GET" && request.method !== "POST") return answer(405)
    const name = new URL(request.url).pathname.slice(1)
    if (!/^[\da-f]{32}$/.test(name)) return answer(404)
    if (Number(request.headers.get("content-length")) > MOST_LETTERS) return answer(413)
    // The signal says when the phone has gone. It is only passed on if named.
    return env.MEETINGS.get(env.MEETINGS.idFromName(name)).fetch(request, { signal: request.signal })
  },
}

/** A request that waits, and how to answer it. */
interface Waiting {
  reply: string
  end(response: Response): void
}

/** Where the two phones of one invitation meet. There is one for each name, and it only remembers who waits now. */
export class Meeting {
  private inviting: Waiting | undefined
  private replying: Waiting | undefined

  async fetch(request: Request): Promise<Response> {
    if (request.method === "GET") {
      if (this.replying) {
        const { reply, end } = this.replying
        end(answer(200))
        return answer(200, reply)
      }
      // Only the phone that invited asks, so this is the same one again, whose earlier request may have been cut off.
      this.inviting?.end(answer(204))
      return this.wait("inviting", "", request.signal)
    }
    const reply = await request.text()
    if (reply.length > MOST_LETTERS) return answer(413)
    if (this.inviting) {
      this.inviting.end(answer(200, reply))
      return answer(200)
    }
    // Somebody else who opened the invitation doesn't push out the first. The same phone may ask again.
    if (this.replying && this.replying.reply !== reply) return answer(409)
    this.replying?.end(answer(204))
    return this.wait("replying", reply, request.signal)
  }

  private wait(as: "inviting" | "replying", reply: string, gone: AbortSignal): Promise<Response> {
    return new Promise((resolve) => {
      const end = (response: Response) => {
        clearTimeout(timer)
        this[as] = undefined
        resolve(response)
      }
      const waiting = { reply, end }
      const giveUp = () => {
        if (this[as] === waiting) end(answer(204))
      }
      const timer = setTimeout(giveUp, PATIENCE_MS)
      this[as] = waiting
      if (gone.aborted) giveUp()
      else gone.addEventListener("abort", giveUp)
    })
  }
}
