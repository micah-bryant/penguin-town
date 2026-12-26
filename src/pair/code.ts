// The short codes two browsers swap to find each other on the same Wi-Fi.
//
// A browser describes a connection in some 600 characters, nearly all of them the same every time. A code holds only
// the rest: a name and password for this one connection, the fingerprint of its key, and where to reach it.

/** Thrown when a code can't be made or used. The player sees the message as it is written. */
export class CodeError extends Error {}

const MOST_ADDRESSES = 4
const FINGERPRINT_BYTES = 32
const HIDDEN = 1
const PLAIN = 2

const UUID = /^([\da-f]{8})-([\da-f]{4})-([\da-f]{4})-([\da-f]{4})-([\da-f]{12})\.local$/i

/** Home networks only, so that a code can't make a browser contact a place on the internet. */
function isHome([a, b]: readonly number[]): boolean {
  return a === 10 || (a === 172 && b! >= 16 && b! < 32) || (a === 192 && b === 168)
}

const fromHex = (hex: string) => hex.match(/../g)!.map((pair) => Number.parseInt(pair, 16))
export const toHex = (bytes: Uint8Array) => Array.from(bytes, (byte) => byte.toString(16).padStart(2, "0"))

/** Bytes as text that can stand in a link. */
export const pack = (bytes: Iterable<number>) =>
  btoa(String.fromCharCode(...bytes))
    .replaceAll("+", "-")
    .replaceAll("/", "_")
    .replace(/=+$/, "")

/** The bytes in such a text. Fails if it isn't one. */
export const unpack = (text: string) =>
  Uint8Array.from(atob(text.replaceAll("-", "+").replaceAll("_", "/")), (character) => character.charCodeAt(0))

/** An address as bytes: most browsers hide it behind a random name that only works on the same network. */
function packAddress(address: string): number[] | undefined {
  const hidden = address.match(UUID)
  if (hidden) return [HIDDEN, ...fromHex(hidden.slice(1).join(""))]
  const plain = /^\d+(\.\d+){3}$/.test(address) ? address.split(".").map(Number) : []
  return isHome(plain) ? [PLAIN, ...plain] : undefined
}

/** Text as bytes, after its length. */
const packText = (value: string) => [value.length, ...new TextEncoder().encode(value)]

/** Makes a code from the description a browser gives of its side of the connection. */
export function writeCode(sdp: string): string {
  const find = (pattern: RegExp) => {
    const found = sdp.match(pattern)?.[1]
    if (!found) throw new CodeError("This browser can't connect to another device.")
    return found
  }
  const addresses = [...sdp.matchAll(/^a=candidate:\S+ 1 udp \d+ (\S+) (\d+) typ host/gim)].flatMap(
    ([, name, port]) => {
      const address = packAddress(name!)
      return address ? [[...address, Number(port) >> 8, Number(port) & 255]] : []
    },
  )
  if (addresses.length === 0) throw new CodeError("This device doesn't seem to be on a home network.")
  return pack([
    ...packText(find(/^a=ice-ufrag:(\S+)/m)),
    ...packText(find(/^a=ice-pwd:(\S+)/m)),
    ...fromHex(find(/^a=fingerprint:sha-256 (\S+)/im).replaceAll(":", "")),
    ...addresses.slice(0, MOST_ADDRESSES).flat(),
  ])
}

/** Turns a code from the other player back into a description. It could contain anything, so every part is checked. */
export function readCode(code: string, type: "offer" | "answer"): RTCSessionDescriptionInit {
  const broken = new CodeError("That code isn't complete. Copy all of it and try again.")
  if (!/^[\w-]{60,400}$/.test(code)) throw broken
  let bytes: Uint8Array
  try {
    bytes = unpack(code)
  } catch {
    throw broken
  }

  let position = 0
  const take = (count: number) => {
    const taken = bytes.slice(position, (position += count))
    if (taken.length !== count) throw broken
    return taken
  }
  // Only these characters are allowed, so nothing in a code can add lines of its own to the description.
  const takeText = (shortest: number) => {
    const text = String.fromCharCode(...take(take(1)[0]!))
    if (text.length < shortest || !/^[\w+/-]+$/.test(text)) throw broken
    return text
  }

  const name = takeText(4)
  const password = takeText(22)
  const fingerprint = toHex(take(FINGERPRINT_BYTES)).join(":").toUpperCase()
  const addresses: string[] = []
  while (position < bytes.length) {
    const kind = take(1)[0]
    let address: string
    if (kind === HIDDEN) {
      address = `${toHex(take(16))
        .join("")
        .replace(/(.{8})(.{4})(.{4})(.{4})(.{12})/, "$1-$2-$3-$4-$5")}.local`
    } else if (kind === PLAIN) {
      const plain = [...take(4)]
      if (!isHome(plain)) throw broken
      address = plain.join(".")
    } else throw broken
    const [high, low] = take(2)
    addresses.push(`a=candidate:${addresses.length} 1 udp 2122260223 ${address} ${high! * 256 + low!} typ host`)
  }
  if (addresses.length === 0 || addresses.length > MOST_ADDRESSES) throw broken

  const lines = [
    "v=0",
    "o=- 1 1 IN IP4 127.0.0.1",
    "s=-",
    "t=0 0",
    "a=group:BUNDLE 0",
    "m=application 9 UDP/DTLS/SCTP webrtc-datachannel",
    "c=IN IP4 0.0.0.0",
    ...addresses,
    `a=ice-ufrag:${name}`,
    `a=ice-pwd:${password}`,
    `a=fingerprint:sha-256 ${fingerprint}`,
    `a=setup:${type === "offer" ? "actpass" : "active"}`,
    "a=mid:0",
    "a=sctp-port:5000",
  ]
  return { type, sdp: lines.map((line) => `${line}\r\n`).join("") }
}
