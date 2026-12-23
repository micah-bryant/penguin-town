import { afterEach, beforeEach, expect, test, vi } from "vitest"

const DOJO = "rooms/dojo"
/** The browser's storage: what is kept, by its address. */
const kept = new Map<string, Response>()
const server = vi.fn<(address: string, options?: RequestInit) => Promise<Response>>()
const read = async (file: ArrayBuffer) => {
  const text = new TextDecoder().decode(file)
  if (text !== "the Dojo") throw new Error(`it can't be read: ${text}`)
  return text
}
let files: typeof import("../../src/render/files")

/** What comes of a promise once all waiting is over. */
async function outcome<T>(promise: Promise<T>) {
  const [settled] = await Promise.all([Promise.allSettled([promise]), vi.runAllTimersAsync()])
  return settled[0]!.status === "fulfilled" ? settled[0]!.value : String((settled[0] as PromiseRejectedResult).reason)
}

beforeEach(async () => {
  vi.useFakeTimers()
  vi.stubEnv("PROD", true)
  vi.stubGlobal("fetch", server)
  const storage = {
    match: async (address: string) => kept.get(address)?.clone(),
    put: async (address: string, answer: Response) => void kept.set(address, answer),
    delete: async (address: string) => kept.delete(address),
  }
  vi.stubGlobal("caches", { open: async () => storage })
  kept.clear()
  server.mockReset().mockImplementation(async () => new Response("the Dojo"))
  vi.resetModules()
  files = await import("../../src/render/files")
})
afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllEnvs()
  vi.unstubAllGlobals()
})

test("a file that fails to download for a moment is fetched again, and what came instead isn't kept", async () => {
  server.mockResolvedValueOnce(new Response("too busy", { status: 503 }))
  expect(await outcome(files.download(DOJO, read))).toBe("the Dojo")
  expect(await outcome(files.download(DOJO, read))).toBe("the Dojo")
  expect(server).toHaveBeenCalledTimes(2)
})

test("a file that never comes is given up in the end, with what went wrong", async () => {
  server.mockRejectedValue(new Error("no connection"))
  expect(await outcome(files.download(DOJO, read))).toContain("no connection")
  expect(server).toHaveBeenCalledTimes(3)
  expect(kept.size).toBe(0)
})

test("a file that can't be read, whether just fetched or kept, is replaced by a good one", async () => {
  server.mockResolvedValueOnce(new Response("the Do"))
  expect(await outcome(files.download(DOJO, read))).toBe("the Dojo")
  expect(server.mock.lastCall![1]).toEqual({ cache: "reload" }) // as the browser may keep the bad one for a while too
  for (const address of kept.keys()) kept.set(address, new Response("the Do"))
  expect(await outcome(files.download(DOJO, read))).toBe("the Dojo")
  expect(await outcome(files.download(DOJO, read))).toBe("the Dojo")
  expect(server).toHaveBeenCalledTimes(3)
})

test("a room opened while it is being fetched ahead isn't fetched twice", async () => {
  files.downloadAhead(DOJO)
  expect(await outcome(files.download(DOJO, read))).toBe("the Dojo")
  expect(server).toHaveBeenCalledTimes(1)
})
