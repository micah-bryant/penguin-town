import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { type PetHome, petAt, waitAtHome } from "../../src/sim/pets"
import { seedChance } from "./luck"

// What pets do on their own, where they live.

beforeEach(seedChance)
afterEach(() => void vi.restoreAllMocks())

/** Where a pet is over some minutes at home. */
function over(home: PetHome) {
  const pet = petAt(home, 0, home)
  return Array.from({ length: 180 * 20 }, () => {
    waitAtHome(pet, 0.05)
    const { x, y, z, hops } = pet
    return { x, y, z, hops, far: Math.hypot(x - home.x, z - home.z) }
  })
}

const HOME = { x: 1, y: 0.2, z: 2, heading: 1 }

test("on its shelf a pet stays where it is, and gives a hop now and then", () => {
  const seen = over(HOME)
  expect(Math.max(...seen.map(({ far }) => far))).toBe(0)
  expect(seen.at(-1)!.hops).toBeGreaterThan(3)
  expect(seen.filter(({ hops }) => hops % 1 === 0).length / seen.length).toBeGreaterThan(0.7) // on its feet
})

test("on a play floor a pet wanders all about, but no farther than it may", () => {
  const seen = over({ ...HOME, roams: 1 })
  expect(Math.max(...seen.map(({ far }) => far))).toBeLessThanOrEqual(1.001)
  const quarters = new Set(seen.map(({ x, z }) => `${x > HOME.x},${z > HOME.z}`))
  expect(quarters.size).toBe(4)
})

test("a pet that races slides by every point of its round in turn, and is back home in between", () => {
  const round = [
    { x: 1, y: 0.2, z: 2, slide: 3 },
    { x: 4, y: 1, z: 2, slide: 3 },
    { x: 4, y: 1, z: 5, slide: 3 },
  ]
  const seen = over({ ...HOME, round })
  const [, second, third] = round.map((corner) =>
    seen.findIndex(({ x, y, z }) => Math.hypot(x - corner.x, y - corner.y, z - corner.z) < 0.2),
  )
  expect(second).toBeGreaterThan(0)
  expect(third).toBeGreaterThan(second!)
  // It slides rather than hops, once it is down from a hop it was in, and as fast as it says.
  const sliding = seen.filter(({ x, z }) => z === 2 && x > 3 && x < 4)
  for (const { hops } of sliding) expect(hops % 1).toBe(0)
  const steps = seen.slice(1).map(({ x, y, z }, i) => Math.hypot(x - seen[i]!.x, y - seen[i]!.y, z - seen[i]!.z))
  expect(Math.max(...steps) / 0.05).toBeCloseTo(3)
  const laps = seen.filter(({ far }, i) => far === 0 && seen[i - 1] && seen[i - 1]!.far > 0)
  expect(laps.length).toBeGreaterThan(3)
})
