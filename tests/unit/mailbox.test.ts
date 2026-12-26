import { afterEach, beforeEach, expect, test, vi } from "vitest"
import worker, { Meeting } from "../../mailbox/worker"
import { MAILBOX } from "../../src/pair/mailboxAddress"
import { collectReply, lock, offerReply, openMailbox, unlock } from "../../src/pair/mailbox"

const NAME = "0123456789abcdef0123456789abcdef"
const ORIGIN = "https://micah-bryant.github.io"

let meetings: Map<unknown, Meeting>
const env = {
  MEETINGS: {
    idFromName: (name: string) => name,
    get(id: unknown) {
      if (!meetings.has(id)) meetings.set(id, new Meeting())
      return { fetch: (request: Request, init: RequestInit) => meetings.get(id)!.fetch(new Request(request, init)) }
    },
  },
}
const ask = (init: RequestInit = {}, path = `/${NAME}`, origin = ORIGIN) =>
  worker.fetch(new Request(`${MAILBOX}${path}`, { headers: { origin }, ...init }), env)
const offer = (body: string, signal?: AbortSignal) => ask({ method: "POST", body, ...(signal && { signal }) })
const read = async (response: Promise<Response>) => [(await response).status, await (await response).text()]

beforeEach(() => {
  meetings = new Map()
  vi.useFakeTimers()
})
afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllGlobals()
})

test("a reply is handed over whichever phone comes first, and only once", async () => {
  const waiting = ask()
  expect(await read(offer("one"))).toEqual([200, ""])
  expect(await read(waiting)).toEqual([200, "one"])

  const offering = offer("two")
  expect(await read(ask())).toEqual([200, "two"])
  expect(await read(offering)).toEqual([200, ""])

  const again = ask()
  await vi.advanceTimersByTimeAsync(25_000)
  expect(await read(again)).toEqual([204, ""])
})

test("when nobody comes, or the phone goes away, nothing is kept", async () => {
  const early = offer("one")
  await vi.advanceTimersByTimeAsync(25_000)
  expect(await read(early)).toEqual([204, ""])
  const phone = new AbortController()
  const left = offer("two", phone.signal)
  await vi.advanceTimersByTimeAsync(1000)
  phone.abort()
  expect(await read(left)).toEqual([204, ""])
  const waiting = ask()
  await vi.advanceTimersByTimeAsync(25_000)
  expect(await read(waiting)).toEqual([204, ""])
  expect(vi.getTimerCount()).toBe(0) // a meeting that waits for nothing costs nothing
})

test("a second reply doesn't push out the first, but a phone that asks again takes its own place", async () => {
  const first = offer("one")
  await vi.advanceTimersByTimeAsync(0)
  expect(await read(offer("other"))).toEqual([409, ""])
  const again = offer("one")
  expect(await read(first)).toEqual([204, ""])
  expect(await read(ask())).toEqual([200, "one"])
  expect(await read(again)).toEqual([200, ""])

  const cutOff = ask()
  await vi.advanceTimersByTimeAsync(0)
  const back = ask()
  expect(await read(cutOff)).toEqual([204, ""])
  await offer("two")
  expect(await read(back)).toEqual([200, "two"])
})

test("anything but a short reply from the game to a proper name is refused", async () => {
  expect((await ask({}, `/${NAME}`, "https://example.com")).status).toBe(403)
  expect((await ask({ method: "PUT", body: "one" })).status).toBe(405)
  for (const path of ["/", "/hello", `/${NAME}0`, `/${NAME}/x`]) expect((await ask({}, path)).status).toBe(404)
  expect((await offer("x".repeat(1001))).status).toBe(413)
  expect(meetings.get(NAME)).toBeDefined() // only the one that was too long got that far
  expect(meetings.size).toBe(1)
})

test("only the invitation's secret unlocks a reply, and not one that was changed", async () => {
  const [mine, same, other] = await Promise.all(["secret", "secret", "another"].map(openMailbox))
  expect(mine!.address).toBe(same!.address)
  expect(mine!.address).not.toBe(other!.address)
  const locked = await lock(mine!.key, "reply")
  expect(await unlock(same!.key, locked)).toBe("reply")
  await expect(unlock(other!.key, locked)).rejects.toMatchObject({ name: "OperationError" })
  const changed = locked.slice(0, 20) + (locked[20] === "A" ? "B" : "A") + locked.slice(21)
  await expect(unlock(mine!.key, changed)).rejects.toMatchObject({ name: "OperationError" })
})

test("the first phone goes on past errors and what it can't unlock, and the second offers until it is stopped", async () => {
  vi.useRealTimers() // locking doesn't wait for made-up time
  const { address } = await openMailbox("secret")
  const answers = [() => Promise.reject(new TypeError("offline")), () => Promise.resolve(new Response("rubbish"))]
  vi.stubGlobal("document", new EventTarget())
  vi.stubGlobal("fetch", (url: string, init: RequestInit) => {
    expect(url).toBe(address)
    return (init.method !== "POST" && answers.shift()?.()) || ask(init, new URL(url).pathname)
  })
  const done = new AbortController()
  const taken: string[] = []
  await Promise.all([
    offerReply("secret", "reply", done.signal),
    collectReply("secret", done.signal, (reply) => {
      taken.push(reply)
      done.abort()
    }),
  ])
  expect(taken).toEqual(["reply"])
  expect(answers).toEqual([])
})
