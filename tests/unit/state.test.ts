import { expect, test, vi } from "vitest"
import { GRID_SIZE, isLand, type Rotation } from "../../src/sim/grid"
import { Island } from "../../src/sim/state"

const at = (x: number, z: number, rotation: Rotation = 0) => ({ x, z, rotation })

test.each([
  // The Pizza Parlor is 3 wide and 2 deep; quarter turns swap that.
  [0, 3, 2],
  [1, 2, 3],
  [2, 3, 2],
  [3, 2, 3],
] as const)("rotation %i covers %i x %i tiles", (rotation, width, depth) => {
  const island = new Island()
  expect(island.place("pizzaParlor", at(10, 12, rotation))).toBe(true)
  const covered = []
  for (let z = 0; z < GRID_SIZE; z++) {
    for (let x = 0; x < GRID_SIZE; x++) if (island.objectAt(x, z)) covered.push([x, z])
  }
  const expected = []
  for (let z = 12; z < 12 + depth; z++) for (let x = 10; x < 10 + width; x++) expected.push([x, z])
  expect(covered).toEqual(expected)
})

test.each([
  [-1, 15],
  [15, -1],
  [0, 0],
  [GRID_SIZE - 1, 15],
  [15, GRID_SIZE - 1],
])("refuses to build in the sea at %i, %i", (x, z) => {
  expect(new Island().place("igloo", at(x, z))).toBe(false)
})

test("builds right up to the shore", () => {
  const shore = Array.from({ length: GRID_SIZE }, (_, x) => x).find((x) => isLand(x, 15))!
  expect(new Island().place("bench", at(shore - 1, 15))).toBe(false)
  expect(new Island().place("bench", at(shore, 15))).toBe(true)
})

test("there can only be one of a landmark, until it is removed", () => {
  const island = new Island()
  expect(island.isTaken("coffeeShop")).toBe(false)
  island.place("coffeeShop", at(10, 12))
  expect(island.isTaken("coffeeShop")).toBe(true)
  expect(island.place("coffeeShop", at(14, 12))).toBe(false)
  const { id } = island.objectAt(10, 12)!
  expect(island.move(id, at(14, 12))).toBe(true)
  island.remove(id)
  expect(island.place("coffeeShop", at(10, 12))).toBe(true)
})

test("igloos and decorations can be repeated", () => {
  const island = new Island()
  expect(island.place("igloo", at(10, 12))).toBe(true)
  expect(island.place("igloo", at(12, 12))).toBe(true)
  expect(island.place("bench", at(15, 12))).toBe(true)
  expect(island.place("bench", at(16, 12))).toBe(true)
})

test("refuses to overlap, but allows neighbors to touch", () => {
  const island = new Island()
  island.place("igloo", at(12, 12))
  expect(island.place("bench", at(13, 13))).toBe(false)
  expect(island.place("bench", at(14, 13))).toBe(true)
  expect([...island.objects]).toHaveLength(2)
})

test("moving frees the old tiles and may overlap where it stood", () => {
  const island = new Island()
  island.place("igloo", at(12, 12))
  const { id } = island.objectAt(12, 12)!
  expect(island.move(id, at(13, 12, 1))).toBe(true)
  expect(island.objectAt(12, 12)).toBeUndefined()
  expect(island.objectAt(14, 13)).toMatchObject({ id, x: 13, z: 12, rotation: 1 })
})

test("a blocked move changes nothing", () => {
  const island = new Island()
  island.place("igloo", at(15, 15))
  island.place("igloo", at(19, 15))
  const { id } = island.objectAt(15, 15)!
  const changed = vi.fn<() => void>()
  island.onChange(changed)
  expect(island.move(id, at(18, 15))).toBe(false)
  expect(island.objectAt(15, 15)?.id).toBe(id)
  expect(changed).not.toHaveBeenCalled()
})

test("a painted line fills the free tiles along it and tells listeners once", () => {
  const island = new Island()
  island.place("igloo", at(14, 20))
  const changed = vi.fn<() => void>()
  island.onChange(changed)
  const line = [10, 11, 12, 13, 14, 15, 16].map((x) => ({ x, z: 20 }))
  expect(island.placeEach("path", line, 0)).toBe(true)
  expect(changed).toHaveBeenCalledOnce()
  expect(line.map(({ x, z }) => island.objectAt(x, z)?.type)).toEqual([
    ...Array(4).fill("path"),
    "igloo",
    "igloo",
    "path",
  ])
  expect(island.placeEach("path", line, 0)).toBe(false) // nothing left to fill
  expect(changed).toHaveBeenCalledOnce()
})

test("removing frees every tile", () => {
  const island = new Island()
  island.place("pizzaParlor", at(10, 10))
  island.remove(island.objectAt(10, 10)!.id)
  expect([...island.objects]).toEqual([])
  expect(island.place("pizzaParlor", at(10, 10))).toBe(true)
})

test("a lighthouse can't be moved away from the sea", () => {
  const island = new Island()
  island.load([{ type: "lighthouse", x: 4, z: 15, rotation: 0 }])
  const { id } = island.objectAt(4, 15)!
  expect(island.move(id, at(15, 15))).toBe(false)
  expect(island.move(id, at(3, 16))).toBe(true)
})
