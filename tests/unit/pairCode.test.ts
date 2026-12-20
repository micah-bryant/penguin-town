import { expect, test } from "vitest"
import { CodeError, readCode, writeCode } from "../../src/pair/code"

const NAME = "3f2a9c10-7b4e-4d21-9a55-0c1d2e3f4a5b.local"
const FINGERPRINT = Array.from({ length: 32 }, (_, i) => (i * 7).toString(16).padStart(2, "0").toUpperCase()).join(":")

/** What a browser says about itself, with these addresses. */
const description = (...addresses: string[]) =>
  [
    "v=0",
    ...addresses.map((address, i) => `a=candidate:${i} 1 udp 2113937151 ${address} 54321 typ host generation 0`),
    "a=ice-ufrag:aB3+",
    "a=ice-pwd:abcdefghijklmnopqrstuv/1",
    `a=fingerprint:sha-256 ${FINGERPRINT}`,
    "",
  ].join("\r\n")

/** Changes a code's bytes, as somebody with bad intentions could. */
function tamper(code: string, change: (bytes: number[]) => number[]): string {
  const bytes = Array.from(atob(code.replaceAll("-", "+").replaceAll("_", "/")), (each) => each.charCodeAt(0))
  return btoa(String.fromCharCode(...change(bytes)))
    .replaceAll("+", "-")
    .replaceAll("/", "_")
    .replace(/=+$/, "")
}

test("a code carries everything the other browser needs, and is short", () => {
  const code = writeCode(description(NAME, "192.168.1.20"))
  expect(code.length).toBeLessThan(130)
  const { sdp } = readCode(code, "offer")
  for (const part of [
    `${NAME} 54321`,
    "192.168.1.20 54321",
    "ufrag:aB3+\r\n",
    "pwd:abcdefghijklmnopqrstuv/1\r\n",
    FINGERPRINT,
  ])
    expect(sdp).toContain(part)
})

test("addresses on the internet are left out, and refused when somebody puts one in", () => {
  expect(() => writeCode(description("8.8.8.8"))).toThrow(CodeError)
  const home = writeCode(description("192.168.1.20"))
  expect(readCode(writeCode(description("8.8.8.8", "192.168.1.20")), "offer").sdp).not.toContain("8.8.8.8")
  const elsewhere = tamper(home, (bytes) => [...bytes.slice(0, -6), 8, 8, 8, 8, ...bytes.slice(-2)])
  expect(() => readCode(elsewhere, "offer")).toThrow(CodeError)
})

test("a code can't slip extra lines into the description", () => {
  const code = tamper(writeCode(description(NAME)), (bytes) => bytes.with(2, 13).with(3, 10))
  expect(() => readCode(code, "offer")).toThrow(CodeError)
})

test("incomplete and made-up codes are refused", () => {
  const code = writeCode(description(NAME))
  const tooMany = tamper(code, (bytes) => [...bytes, ...Array<number[]>(4).fill(bytes.slice(-19)).flat()])
  for (const bad of ["", "hello", "!".repeat(100), "A".repeat(100), code.slice(0, -4), `${code}AAAA`, tooMany])
    expect(() => readCode(bad, "answer"), bad).toThrow(CodeError)
})
