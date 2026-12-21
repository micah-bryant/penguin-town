import { expect, test } from "vitest"
import { clockText } from "../../src/render/clock"

test.each([
  [0, 5, "12:05"],
  [4, 57, "4:57"],
  [12, 0, "12:00"],
  [13, 7, "1:07"],
  [23, 59, "11:59"],
])("%i:%i shows as %s, in 12-hour time like the original clock", (hours, minutes, shown) => {
  expect(clockText(new Date(2026, 11, 20, hours, minutes))).toBe(shown)
})
