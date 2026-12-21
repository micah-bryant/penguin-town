import { expect, test } from "vitest"
import { middleOf, type Point, SHORE_REACH, type Spot, spotAimedAt, spotsThatSuit } from "../../src/sim/grid"
import { Island } from "../../src/sim/state"

const distance = (spot: Spot, point: Point) => {
  const middle = middleOf("dock", spot)
  return Math.hypot(middle.x - point.x, middle.z - point.z)
}

/** How far the nearest spot where a dock fits on an island is from a point. */
const nearestFree = (island: Island, point: Point) =>
  Math.min(...spotsThatSuit("dock").flatMap((each) => (island.canPlace("dock", each) ? [distance(each, point)] : [])))

test.each([
  ["in the west", { x: 3, z: 22 }, { x: 0, z: 20, rotation: 3 }],
  ["in the north", { x: 25, z: 5 }, { x: 23, z: 5, rotation: 2 }],
  ["in the east", { x: 43, z: 20 }, { x: 42, z: 18, rotation: 1 }],
  ["in the south", { x: 28, z: 41 }, { x: 26, z: 39, rotation: 0 }],
] as const)("a dock aimed at the coast %s turns to face the sea and slides to the nearest spot", (_, aim, expected) => {
  const island = new Island()
  const { spot, allowed } = spotAimedAt("dock", 0, aim, (each) => island.canPlace("dock", each))
  expect({ spot, allowed }).toEqual({ spot: expected, allowed: true })
  expect(distance(spot, aim)).toBe(nearestFree(island, aim))
})

test("a dock slides past a spot that is taken, to the nearest free one", () => {
  const aim = { x: 3, z: 22 }
  const island = new Island()
  island.place("bench", { x: 3, z: 23, rotation: 0 }) // on the back row of the nearest spot, at one end
  const { spot, allowed } = spotAimedAt("dock", 0, aim, (each) => island.canPlace("dock", each))
  expect({ spot, allowed }).toEqual({ spot: { x: 0, z: 19, rotation: 3 }, allowed: true })
  expect(distance(spot, aim)).toBe(nearestFree(island, aim))
})

test("a dock being moved can slide onto tiles of its own spot", () => {
  const island = new Island()
  island.place("dock", { x: 0, z: 20, rotation: 3 })
  const { id } = island.objectAt(0, 20)!
  const { spot, allowed } = spotAimedAt("dock", 3, { x: 2, z: 23.2 }, (each) => island.canPlace("dock", each, id))
  expect({ spot, allowed }).toEqual({ spot: { x: 0, z: 21, rotation: 3 }, allowed: true })
  expect(island.move(id, spot)).toBe(true)
})

test("a dock snaps to the shore from as far as SHORE_REACH, and no farther", () => {
  const island = new Island()
  const aimed = (x: number) => spotAimedAt("dock", 0, { x, z: 22 }, (each) => island.canPlace("dock", each))
  // The nearest spot's middle is at 2, 22.
  expect(aimed(2 + SHORE_REACH - 0.1)).toEqual({ spot: { x: 0, z: 20, rotation: 3 }, allowed: true })
  expect(aimed(2 + SHORE_REACH + 0.1).allowed).toBe(false)
  expect(SHORE_REACH).toBe(6) // near enough to find, without catching a pointer meant for the middle of the island
})

test("away from the coast, a dock shows where it is aimed, and doesn't fit", () => {
  const middle = { x: 23, z: 23 }
  expect(spotAimedAt("dock", 1, middle, () => true)).toEqual({ spot: { x: 21, z: 21, rotation: 1 }, allowed: true })
  const island = new Island()
  expect(spotAimedAt("dock", 1, middle, (each) => island.canPlace("dock", each))).toEqual({
    spot: { x: 21, z: 21, rotation: 1 },
    allowed: false,
  })
  // Out where the coast has no spot for it, as along the diagonal south-east, it doesn't fit either.
  const southEast = { x: 37, z: 35 }
  expect(nearestFree(island, southEast)).toBeGreaterThan(SHORE_REACH)
  expect(spotAimedAt("dock", 0, southEast, (each) => island.canPlace("dock", each)).allowed).toBe(false)
})

test("what doesn't stand on the shore stays where it is aimed, turned as it is", () => {
  const island = new Island()
  const { spot, allowed } = spotAimedAt("lighthouse", 2, { x: 23, z: 23 }, (each) =>
    island.canPlace("lighthouse", each),
  )
  expect(spot).toEqual({ x: 22, z: 22, rotation: 2 })
  expect(allowed).toBe(false)
})
