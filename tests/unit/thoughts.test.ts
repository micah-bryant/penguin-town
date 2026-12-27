import { expect, test } from "vitest"
import { standingAt, type Walker } from "../../src/sim/cast"
import { Thoughts } from "../../src/sim/thoughts"

/** Somebody who has just started something, thinking of this. */
function thinking(bubble?: string): Walker {
  const stay = { pose: "stand", seconds: 60, heading: 0, bubble } as const
  const hangout = { key: "", steps: [{ x: 0, y: 0, z: 0, stay }], pets: false }
  const rest = { pose: "stand", time: 0, seconds: 60, distance: 0 } as const
  return { ...standingAt(0, 0, 0, 0, "walk"), rest: { ...rest }, outing: { hangout, step: 0 } }
}

test("one thought shows at a time, and nobody has one for a while after it", () => {
  const thoughts = new Thoughts()
  const all = [thinking(), thinking("☕"), thinking("🥤")]
  const shown: string[] = []
  for (let clock = 0; clock < 60; clock += 0.5) {
    if (clock % 5 === 0) for (const { rest } of all) rest!.time = 0 // they start something again and again
    shown.push(thoughts.at(clock, all)?.text ?? "-")
    for (const { rest } of all) rest!.time += 0.5
  }
  const spells = shown.join("").match(/([^-]+|-+)/g)!
  expect(shown[0]).toBe("☕")
  expect(shown.filter((text) => text !== "-").length).toBeLessThan(shown.length / 2)
  expect(spells.length).toBeGreaterThan(3)
})

test("a thought goes with whoever leaves, and nobody thinks of what it began long ago", () => {
  const thoughts = new Thoughts()
  const guest = thinking("☕")
  expect(thoughts.at(0, [guest])).toMatchObject({ walker: guest, text: "☕" })
  guest.rest = undefined
  expect(thoughts.at(0.1, [guest])).toBeUndefined()
  const other = thinking("🥤")
  other.rest!.time = 20
  expect(thoughts.at(60, [other])).toBeUndefined()
})
