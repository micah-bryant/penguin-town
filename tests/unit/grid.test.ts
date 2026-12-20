import { expect, test } from "vitest"
import { tilesBetween } from "../../src/sim/grid"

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
