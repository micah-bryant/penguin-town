import { vi } from "vitest"

/** Makes chance the same in every run: a fixed sequence, from the Park-Miller generator. */
export function seedChance() {
  let state = 1
  vi.spyOn(Math, "random").mockImplementation(() => (state = (state * 48271) % 2147483647) / 2147483647)
}
