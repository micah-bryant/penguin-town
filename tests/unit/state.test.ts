import { expect, test, vi } from "vitest"
import { GRID_SIZE, type Rotation } from "../../src/sim/grid"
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
  expect(island.place("pizzaParlor", at(5, 7, rotation))).toBe(true)
  const covered = []
  for (let z = 0; z < GRID_SIZE; z++) {
    for (let x = 0; x < GRID_SIZE; x++) if (island.objectAt(x, z)) covered.push([x, z])
  }
  const expected = []
  for (let z = 7; z < 7 + depth; z++) for (let x = 5; x < 5 + width; x++) expected.push([x, z])
  expect(covered).toEqual(expected)
})

test.each([
  [-1, 0],
  [0, -1],
  [GRID_SIZE - 1, 0],
  [0, GRID_SIZE - 1],
])("refuses to build off the island at %i, %i", (x, z) => {
  expect(new Island().place("igloo", at(x, z))).toBe(false)
})

test("fits exactly into the far corner", () => {
  expect(new Island().place("igloo", at(GRID_SIZE - 2, GRID_SIZE - 2))).toBe(true)
})

test("refuses to overlap, but allows neighbors to touch", () => {
  const island = new Island()
  island.place("igloo", at(4, 4))
  expect(island.place("bench", at(5, 5))).toBe(false)
  expect(island.place("bench", at(6, 5))).toBe(true)
  expect([...island.objects]).toHaveLength(2)
})

test("moving frees the old tiles and may overlap where it stood", () => {
  const island = new Island()
  island.place("igloo", at(4, 4))
  const { id } = island.objectAt(4, 4)!
  expect(island.move(id, at(5, 4, 1))).toBe(true)
  expect(island.objectAt(4, 4)).toBeUndefined()
  expect(island.objectAt(6, 5)).toMatchObject({ id, x: 5, z: 4, rotation: 1 })
})

test("a blocked move changes nothing", () => {
  const island = new Island()
  island.place("igloo", at(0, 0))
  island.place("igloo", at(4, 0))
  const { id } = island.objectAt(0, 0)!
  const changed = vi.fn()
  island.onChange(changed)
  expect(island.move(id, at(3, 0))).toBe(false)
  expect(island.objectAt(0, 0)?.id).toBe(id)
  expect(changed).not.toHaveBeenCalled()
})

test("selling frees every tile", () => {
  const island = new Island()
  island.place("pizzaParlor", at(2, 2))
  island.sell(island.objectAt(2, 2)!.id)
  expect([...island.objects]).toEqual([])
  expect(island.place("pizzaParlor", at(2, 2))).toBe(true)
})
