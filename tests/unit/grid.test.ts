import { expect, test } from "vitest"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import {
  coastRadius,
  footprint,
  GRID_SIZE,
  isLand,
  isSea,
  middleOf,
  type Rotation,
  type Spot,
  spotsThatSuit,
  suits,
  tilesBetween,
} from "../../src/sim/grid"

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
  expect(land.length).toBeGreaterThan(800)
  for (const { x, z } of land) {
    expect(Math.min(x, z)).toBeGreaterThan(0)
    expect(Math.max(x, z)).toBeLessThan(GRID_SIZE - 1)
  }
})

/** How many tiles away the nearest tile that passes a test is, counting diagonal steps as one. */
function stepsTo({ x, z }: { x: number; z: number }, passes: (x: number, z: number) => boolean): number {
  for (let reach = 1; reach < GRID_SIZE; reach++) {
    for (let dz = -reach; dz <= reach; dz++)
      for (let dx = -reach; dx <= reach; dx++) if (passes(x + dx, z + dz)) return reach
  }
  return Infinity
}

test("between the land and the sea there is about a tile of beach", () => {
  const beach = everyTile.filter(({ x, z }) => !isLand(x, z) && !isSea(x, z))
  for (const tile of beach) {
    expect(stepsTo(tile, isLand), `${tile.x}, ${tile.z}`).toBeLessThanOrEqual(2)
    expect(stepsTo(tile, isSea), `${tile.x}, ${tile.z}`).toBeLessThanOrEqual(2)
  }
  // Where the coast runs along the tiles, one tile of beach touches both; where it runs slantwise it takes two, neither
  // touching both. The island has enough of the first for more than a third of the beach to touch both.
  const touchingBoth = beach.filter((tile) => stepsTo(tile, isLand) === 1 && stepsTo(tile, isSea) === 1)
  expect(touchingBoth.length).toBeGreaterThan(beach.length / 3)
  // And there is always some beach: land never meets the sea side by side.
  for (const { x, z } of everyTile.filter((tile) => isLand(tile.x, tile.z))) {
    expect([isSea(x + 1, z), isSea(x - 1, z), isSea(x, z + 1), isSea(x, z - 1)], `${x}, ${z}`).not.toContain(true)
  }
})

test("only what needs the coast or the sea can't stand in the middle", () => {
  const middle = { x: 21, z: 21, rotation: 0 } as const
  for (const type of OBJECT_TYPES) {
    expect(suits(type, middle), type).toBe(catalogEntry(type).at === undefined)
  }
})

test("a lighthouse needs the shore", () => {
  const shore = Math.min(...everyTile.filter(({ x, z }) => z === 20 && isLand(x, z)).map(({ x }) => x))
  // Two tiles in from the sea is near enough; three isn't.
  expect(suits("lighthouse", { x: shore + 1, z: 19, rotation: 0 })).toBe(true)
  expect(suits("lighthouse", { x: shore + 2, z: 19, rotation: 0 })).toBe(false)
})

test("the iceberg only floats in open sea, on the map", () => {
  expect(suits("iceberg", { x: 0, z: 0, rotation: 0 })).toBe(true)
  expect(suits("iceberg", { x: GRID_SIZE - 5, z: 0, rotation: 0 })).toBe(true)
  expect(suits("iceberg", { x: GRID_SIZE - 4, z: 0, rotation: 0 })).toBe(false)
  expect(suits("iceberg", { x: -1, z: 0, rotation: 0 })).toBe(false)
  expect(suits("iceberg", { x: 1, z: 8, rotation: 0 })).toBe(false) // partly on the shore
})

/** The tiles of each row of something standing at a spot, from its back row to its front one. */
function rowsOf(type: "dock", spot: Spot) {
  const { width, depth } = footprint(type, spot.rotation)
  const tiles = Array.from({ length: width * depth }, (_, i) => ({
    x: spot.x + (i % width),
    z: spot.z + Math.floor(i / width),
  }))
  // Unturned, its front faces +z; each quarter turn takes it round to +x, -z and -x.
  const back = [spot.z, spot.x, spot.z + depth - 1, spot.x + width - 1][spot.rotation]!
  const across = (tile: { x: number; z: number }) => Math.abs((spot.rotation % 2 === 0 ? tile.z : tile.x) - back)
  return Array.from({ length: 4 }, (_, row) => tiles.filter((tile) => across(tile) === row))
}

const everySpot: Spot[] = Array.from({ length: GRID_SIZE ** 2 * 4 }, (_, i) => ({
  x: i % GRID_SIZE,
  z: Math.floor(i / GRID_SIZE) % GRID_SIZE,
  rotation: Math.floor(i / GRID_SIZE ** 2) as Rotation,
}))

test("the dock stands on the shore: its back row on land and its front row in the sea", () => {
  expect(catalogEntry("dock")).toMatchObject({ at: "shore", width: 4, depth: 4 })
  const onMap = everySpot.filter((spot) => spot.x <= GRID_SIZE - 4 && spot.z <= GRID_SIZE - 4)
  const fitting = onMap.filter((spot) => {
    const [back, , , front] = rowsOf("dock", spot)
    return back!.every(({ x, z }) => isLand(x, z)) && front!.every(({ x, z }) => isSea(x, z))
  })
  expect(onMap.filter((spot) => suits("dock", spot))).toEqual(fitting)
  expect(spotsThatSuit("dock")).toEqual(expect.arrayContaining(fitting))
  expect(spotsThatSuit("dock")).toHaveLength(fitting.length)
})

test.each([
  ["north", 2, -90],
  ["east", 1, 0],
  ["south", 0, 90],
  ["west", 3, 180],
] as const)("on the %s coast, the dock fits turned to face the sea", (_, rotation, towards) => {
  const facing = spotsThatSuit("dock").filter((spot) => {
    const angle = (Math.atan2(spot.z + 2 - GRID_SIZE / 2, spot.x + 2 - GRID_SIZE / 2) * 180) / Math.PI
    return Math.abs(((angle - towards + 540) % 360) - 180) < 30
  })
  expect(facing.length).toBeGreaterThan(0)
  for (const spot of facing) expect(spot.rotation).toBe(rotation)
})

test("wherever the dock fits, the edge of the snow crosses it where its model can meet it", () => {
  // The models of the Dock and the Cove are shaped for this range, in tiles in front of their middle.
  const [NEAREST, FARTHEST] = [-0.88, 0.5]
  for (const spot of spotsThatSuit("dock")) {
    const middle = middleOf("dock", spot)
    const turned = (spot.rotation * Math.PI) / 2
    /** Whether a point is on the snow, some way in front of the dock's middle and to its right. */
    const isSnow = (front: number, right: number) => {
      const x = middle.x + front * Math.sin(turned) + right * Math.cos(turned) - GRID_SIZE / 2
      const z = middle.z + front * Math.cos(turned) - right * Math.sin(turned) - GRID_SIZE / 2
      return Math.hypot(x, z) < coastRadius(Math.atan2(z, x))
    }
    for (let right = -2; right <= 2; right += 0.25) {
      const at = JSON.stringify({ ...spot, right })
      expect(isSnow(NEAREST, right), at).toBe(true)
      expect(isSnow(FARTHEST + 0.01, right), at).toBe(false)
    }
  }
})
