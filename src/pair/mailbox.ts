// Carries the reply back to the phone that sent the invitation, so that it needn't be scanned too.
//
// The invitation holds a secret. Both phones make two things from it: the name of a mailbox on the internet, where they
// meet, and a key that locks the reply. The mailbox (mailbox/worker.ts) never gets the secret, so it can't read or
// change what it passes on.
import { pack, toHex, unpack } from "./code"
import { MAILBOX } from "./mailboxAddress"

/** How long to keep asking. */
const GIVE_UP_MS = 600_000
/** Longer than the mailbox lets a request wait, so only one that was cut off takes this long. */
const CUT_OFF_MS = 35_000
const PAUSE_MS = 2000
const IV_BYTES = 12

const encode = (text: string) => new TextEncoder().encode(text)

/** A secret for an invitation, or none where there is no mailbox, or the browser can't lock a reply. */
export const newSecret = () =>
  MAILBOX && isSecureContext ? pack(crypto.getRandomValues(new Uint8Array(16))) : undefined

/** What both phones make from the secret. */
export async function openMailbox(secret: string) {
  const source = await crypto.subtle.importKey("raw", encode(secret), "HKDF", false, ["deriveBits", "deriveKey"])
  const from = (label: string) => ({ name: "HKDF", hash: "SHA-256", salt: new Uint8Array(), info: encode(label) })
  const name = new Uint8Array(await crypto.subtle.deriveBits(from("mailbox name"), source, 128))
  const cipher = { name: "AES-GCM", length: 256 }
  const key = await crypto.subtle.deriveKey(from("reply key"), source, cipher, false, ["encrypt", "decrypt"])
  return { address: `${MAILBOX}/${toHex(name).join("")}`, key }
}

export async function lock(key: CryptoKey, reply: string): Promise<string> {
  const iv = crypto.getRandomValues(new Uint8Array(IV_BYTES))
  const locked = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, key, encode(reply))
  return pack(new Uint8Array([...iv, ...new Uint8Array(locked)]))
}

/** Fails if the reply was locked with another key, or changed on the way. */
export async function unlock(key: CryptoKey, locked: string): Promise<string> {
  const bytes = unpack(locked)
  const iv = bytes.slice(0, IV_BYTES)
  return new TextDecoder().decode(await crypto.subtle.decrypt({ name: "AES-GCM", iv }, key, bytes.slice(IV_BYTES)))
}

/** Asks again and again until `stopped`, with a pause unless `ask` says that the mailbox only had nobody there yet. */
async function keepAsking(stopped: AbortSignal, ask: (signal: AbortSignal) => Promise<boolean>) {
  const done = AbortSignal.any([stopped, AbortSignal.timeout(GIVE_UP_MS)])
  let back = new AbortController()
  // A page that was paused in the background may have lost its request without noticing, so it asks anew.
  document.addEventListener("visibilitychange", () => document.hidden || back.abort(), { signal: done })
  while (!done.aborted) {
    back = new AbortController()
    const signal = AbortSignal.any([done, back.signal])
    const isEarly = await ask(AbortSignal.any([signal, AbortSignal.timeout(CUT_OFF_MS)])).catch(() => false)
    if (isEarly || signal.aborted) continue
    await new Promise<void>((resolve) => {
      setTimeout(resolve, PAUSE_MS)
      signal.addEventListener("abort", () => resolve())
    })
  }
}

/** Asks without anything that would make the browser ask for leave first, which would count as another request. */
async function visit(address: string, options: RequestInit) {
  const response = await fetch(address, { ...options, credentials: "omit", referrerPolicy: "no-referrer" })
  if (!response.ok) throw new Error(`The mailbox answered ${response.status}`)
  return response
}

/** Waits for the reply until `stopped`. `take` fails if it isn't one, and then the next is waited for. */
export async function collectReply(secret: string, stopped: AbortSignal, take: (reply: string) => void) {
  const { address, key } = await openMailbox(secret)
  await keepAsking(stopped, async (signal) => {
    const response = await visit(address, { signal })
    if (response.status === 204) return true
    take(await unlock(key, await response.text()))
    return false
  })
}

/**
 * Offers the reply until `stopped`, which should be when the phones are connected: that the mailbox handed it over
 * doesn't mean that it arrived, as the other phone may be paused.
 */
export async function offerReply(secret: string, reply: string, stopped: AbortSignal) {
  const { address, key } = await openMailbox(secret)
  const body = await lock(key, reply)
  await keepAsking(stopped, async (signal) => (await visit(address, { method: "POST", body, signal })).status === 204)
}
