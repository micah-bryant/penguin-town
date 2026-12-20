import { expect, test } from "vitest"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { GRID_SIZE, isLand, suits, tilesBetween } from "../../src/sim/grid"

const line = (x1: number, z1: number, x2: number, z2: number) => [...tilesBetween({ x: x1, z: z1 }, { x: x2, z: z2 })]

test("a straight line covers each tile once", () => {
  expect(line(2, 5, 5, 5)).toEqual([2, 3, 4, 5].map((x) => ({ x, z: 5 })))
})

test("staying on one tile gives just that tile", () => {
  expect(line(3, 3, 3, 3)).toEqual([{ x: 3, z: 3 }])
})

test.each([
  [0, 0, 7, 3],
  [9, 2, 1, 12],
  [4, 4, 0, 0],
  [5, 9, 6, 1],
])("a diagonal from %i,%i to %i,%i is joined side to side", (x1, z1, x2, z2) => {
  const tiles = line(x1, z1, x2, z2)
  expect(tiles[0]).toEqual({ x: x1, z: z1 })
  expect(tiles.at(-1)).toEqual({ x: x2, z: z2 })
  expect(tiles).toHaveLength(Math.abs(x2 - x1) + Math.abs(z2 - z1) + 1)
  for (const [i, tile] of tiles.slice(1).entries()) {
    expect(Math.abs(tile.x - tiles[i]!.x) + Math.abs(tile.z - tiles[i]!.z)).toBe(1)
  }
})

const everyTile = Array.from({ length: GRID_SIZE ** 2 }, (_, i) => ({ x: i % GRID_SIZE, z: Math.floor(i / GRID_SIZE) }))

test("the island is one piece, with sea all around", () => {
  const land = everyTile.filter(({ x, z }) => isLand(x, z))
  const reached = new Set([land[0]!])
  for (const { x, z } of reached) {
    for (const next of land) if (Math.abs(next.x - x) + Math.abs(next.z - z) === 1) reached.add(next)
  }
  expect(reached.size).toBe(land.length)
  expect(land.length).toBeGreaterThan(400)
  for (const { x, z } of land) {
    expect(Math.min(x, z)).toBeGreaterThan(0)
    expect(Math.max(x, z)).toBeLessThan(GRID_SIZE - 1)
  }
})

test("only what needs the coast or the sea can't stand in the middle", () => {
  const middle = { x: 15, z: 15, rotation: 0 } as const
  for (const type of OBJECT_TYPES) {
    const { coastal = false, afloat = false } = catalogEntry(type)
    expect(suits(type, middle), type).toBe(!coastal && !afloat)
  }
})

test("a lighthouse needs the shore", () => {
  const shore = Math.min(...everyTile.filter(({ x, z }) => z === 15 && isLand(x, z)).map(({ x }) => x))
  // Two tiles in from the sea is near enough; three isn't.
  expect(suits("lighthouse", { x: shore + 1, z: 14, rotation: 0 })).toBe(true)
  expect(suits("lighthouse", { x: shore + 2, z: 14, rotation: 0 })).toBe(false)
})

test("the iceberg only floats in open sea, on the map", () => {
  expect(suits("iceberg", { x: 0, z: 0, rotation: 0 })).toBe(true)
  expect(suits("iceberg", { x: GRID_SIZE - 5, z: 0, rotation: 0 })).toBe(true)
  expect(suits("iceberg", { x: GRID_SIZE - 4, z: 0, rotation: 0 })).toBe(false)
  expect(suits("iceberg", { x: -1, z: 0, rotation: 0 })).toBe(false)
  expect(suits("iceberg", { x: 2, z: 13, rotation: 0 })).toBe(false) // half on the shore
})
