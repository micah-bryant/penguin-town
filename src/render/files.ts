// Fetches the files of models. GitHub Pages lets browsers keep a file for ten minutes only, and calls every file new after
// each release. So they are kept in the browser's own storage as well.

/** The address of each model by its path. Addresses change with the content, so what is kept is never out of date. */
const FILES = import.meta.glob<string>("../models/**/*.glb", { query: "?url", import: "default", eager: true })
const pathOf = (model: string) => `../models/${model}.glb`

export const hasModel = (model: string) => pathOf(model) in FILES

/** Other games on the same site have storage of their own, by other names. */
const STORAGE = "penguin-town-models"
/** Not while developing, when addresses stay the same, nor where the browser has no such storage or refuses it. */
const storage: Promise<Cache | undefined> = (async () =>
  import.meta.env.PROD ? await caches.open(STORAGE) : undefined)().catch(() => undefined)

async function fromStorage(address: string): Promise<ArrayBuffer | undefined> {
  try {
    return await (await (await storage)?.match(address))?.arrayBuffer()
  } catch {
    return undefined
  }
}

async function fetchFile(address: string, options?: RequestInit): Promise<ArrayBuffer> {
  const kept = await fromStorage(address)
  if (kept) return kept
  const answer = await fetch(address, options)
  if (!answer.ok) throw new Error(`${address} was answered with ${answer.status}`)
  const copy = answer.clone()
  void storage.then((open) => open?.put(address, copy)).catch(() => {}) // such as when there is no space left
  return answer.arrayBuffer()
}

/** Files on their way, so that nothing is fetched twice at once. */
const coming = new Map<string, Promise<ArrayBuffer>>()

function fetchModel(model: string, options?: RequestInit) {
  const file = coming.get(model) ?? fetchFile(FILES[pathOf(model)]!, options).finally(() => coming.delete(model))
  coming.set(model, file)
  return file
}

/** Seconds to wait before each further try at a file, since a server or a phone's connection can fail for a moment. */
const TRY_AGAIN_AFTER = [0.5, 2]

/** Calls `fetchIt` until it works, and rejects with the last problem if it still doesn't after the last try. */
async function persistently<T>(fetchIt: () => Promise<T>): Promise<T> {
  for (const seconds of TRY_AGAIN_AFTER)
    try {
      return await fetchIt()
    } catch {
      await new Promise((resolve) => setTimeout(resolve, seconds * 1000))
    }
  return fetchIt()
}

/**
 * Fetches a model and has it read. A file that can't be read, as when it was cut short, is thrown away and fetched again:
 * if it were kept, the room, or the whole island, would never open again.
 */
export function download<T>(model: string, read: (file: ArrayBuffer) => Promise<T>): Promise<T> {
  let options: RequestInit | undefined
  return persistently(async () => {
    const file = await fetchModel(model, options)
    try {
      return await read(file)
    } catch (problem) {
      options = { cache: "reload" } // the browser's other storage, for ten minutes, has the same bad file
      await storage.then((open) => open?.delete(FILES[pathOf(model)]!)).catch(() => {})
      throw problem
    }
  })
}

/**
 * Quietly fetches what may be needed soon, after everything else that is being fetched. It is given up after a while, as
 * a player who wants it by then waits for the same answer.
 */
export function downloadAhead(model: string) {
  const patience = new AbortController()
  const timer = setTimeout(() => patience.abort(), 20_000)
  void fetchModel(model, { priority: "low", signal: patience.signal })
    .catch(() => {})
    .finally(() => clearTimeout(timer))
}

/** Removes what is kept of earlier releases. */
export async function removeOldFiles() {
  const current = new Set(Object.values(FILES).map((address) => new URL(address, location.href).href))
  const open = await storage
  for (const request of (await open?.keys()) ?? []) if (!current.has(request.url)) await open!.delete(request)
}
