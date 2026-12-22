import { expect, test } from "vitest"
import { isDue } from "../../src/render/scene"

/** Pictures drawn each second on a screen that can show `rate`. */
function drawnPerSecond(rate: number, view = {}) {
  let last = 0
  let drawn = 0
  for (let tick = 1; tick <= rate * 10; tick++) {
    const now = (tick * 1000) / rate + (tick % 2) * 0.1 // screens aren't quite even
    if (!isDue(now - last, view)) continue
    last = now
    drawn++
  }
  return drawn / 10
}

test.each([
  [60, 60],
  [90, 90],
  [100, 100],
  [120, 60],
  [144, 72],
])("a screen of %i pictures a second gets %i", (rate, drawn) => expect(drawnPerSecond(rate)).toBe(drawn))

test("a view behind a game is drawn a few times a second, and one that is still every few seconds", () => {
  expect(drawnPerSecond(60, { isBehind: true })).toBeCloseTo(10, 0)
  expect(drawnPerSecond(60, { isStill: true })).toBe(0.2)
  expect(drawnPerSecond(60, { isStill: true, isBehind: true })).toBe(0.2)
})
