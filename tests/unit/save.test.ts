import { expect, test, vi } from "vitest"
import type { ObjectType } from "../../src/sim/catalog"
import { readSave, type SavedObject, SaveError, writeSave } from "../../src/sim/save"
import { Island } from "../../src/sim/state"
import { footprint, GRID_SIZE, isLand, type Rotation, suits, tilesUnder } from "../../src/sim/grid"

const igloo = { type: "igloo", x: 12, z: 12, rotation: 0 }
const save = (changes: object = {}) => JSON.stringify({ version: 4, objects: [igloo], ...changes })

test("an island survives being saved and loaded", () => {
  const island = new Island()
  island.place("coffeeShop", { x: 12, z: 12, rotation: 3 })
  island.place("path", { x: 16, z: 20, rotation: 0 })

  const copy = new Island()
  copy.place("igloo", { x: 12, z: 12, rotation: 0 }) // must be gone afterwards
  copy.load(readSave(writeSave(island.objects)))
  expect(writeSave(copy.objects)).toBe(writeSave(island.objects))
  expect(copy.objectAt(12, 12)).toMatchObject({ type: "coffeeShop", rotation: 3 })
  expect(copy.place("bench", { x: 13, z: 13, rotation: 0 })).toBe(false)
})

test("loading never reuses an id, so nothing stale stays selected", () => {
  const island = new Island()
  island.place("igloo", { x: 12, z: 12, rotation: 0 })
  const { id } = island.objectAt(12, 12)!
  island.load(readSave(save()))
  expect(island.get(id)).toBeUndefined()
})

test("starting over clears the island and tells listeners once", () => {
  const island = new Island()
  island.place("igloo", { x: 12, z: 12, rotation: 0 })
  const changed = vi.fn<() => void>()
  island.onChange(changed)
  island.load([])
  expect([...island.objects]).toEqual([])
  expect(changed).toHaveBeenCalledOnce()
})

test.each([
  ["nothing", ""],
  ["not JSON", "hello"],
  ["null", "null"],
  ["a list", "[]"],
  ["no version", save({ version: undefined })],
  ["an older version", save({ version: 2 })],
  ["a later version", save({ version: 5 })],
  ["no objects", save({ objects: undefined })],
  ["objects that aren't a list", save({ objects: { length: 1 } })],
  ["an empty object", save({ objects: [null] })],
  ["an unknown building", save({ objects: [{ ...igloo, type: "castle" }] })],
  ["a built-in property name as a building", save({ objects: [{ ...igloo, type: "constructor" }] })],
  ["a fraction of a tile", save({ objects: [{ ...igloo, x: 1.5 }] })],
  ["a building off the edge", save({ objects: [{ ...igloo, x: 45 }] })],
  [
    "a bench so far away that adding one tile changes nothing",
    save({ objects: [{ ...igloo, type: "bench", x: 2 ** 53 }] }),
  ],
  ["a bench at the end of the universe", save({ objects: [{ ...igloo, type: "bench", z: 1e308 }] })],
  ["a building before the edge", save({ objects: [{ ...igloo, z: -1 }] })],
  ["a bad rotation", save({ objects: [{ ...igloo, rotation: 4 }] })],
  [
    "two of a landmark",
    save({
      objects: [
        { ...igloo, type: "dojo" },
        { ...igloo, type: "dojo", x: 18 },
      ],
    }),
  ],
  ["a lighthouse far from the sea", save({ objects: [{ ...igloo, type: "lighthouse", x: 15, z: 15 }] })],
  ["an iceberg on land", save({ objects: [{ ...igloo, type: "iceberg" }] })],
  ["overlapping buildings", save({ objects: [igloo, { ...igloo, x: 13 }] })],
])("refuses %s", (_, text) => {
  expect(() => readSave(text)).toThrow(SaveError)
})

test("ignores extra fields instead of keeping them", () => {
  const objects = readSave(
    save({ coins: 10, objects: [{ ...igloo, level: 3, html: "<img>" }], ["__proto__"]: { a: 1 } }),
  )
  expect(objects).toEqual([igloo])
})

/** A save from before the island was lowered to the sea, when its format was version 3. */
const beforeTheBeaches = (objects: object[]) => JSON.stringify({ version: 3, objects })

const placed = (type: ObjectType, x: number, z: number, rotation: Rotation = 0) => ({ type, x, z, rotation })

/** Where the Dock and the Cove stood in the classic layout then, by the old coast and the size they were. */
const OLD_DOCK = placed("dock", 3, 20, 3)
const OLD_COVE = placed("cove", 33, 30)

/** The rest of what stood in the classic layout then, but for its trees: the island most old saves will be like. */
// prettier-ignore
const OLD_CLASSIC_LAYOUT: SavedObject[] = [
  placed("lighthouse", 3, 17), placed("sledMountain", 8, 11), placed("skiLodge", 13, 18), placed("phoneOffice", 17, 17),
  placed("iceRink", 18, 12), placed("sportShop", 22, 12), placed("dojo", 27, 9), placed("snowForts", 21, 17),
  placed("coffeeShop", 13, 24), placed("nightClub", 17, 23), placed("giftShop", 22, 24), placed("igloo", 14, 29),
  placed("igloo", 17, 29), placed("igloo", 20, 29), placed("igloo", 15, 32), placed("igloo", 18, 32),
  placed("hotel", 27, 20), placed("mall", 31, 20), placed("petShop", 27, 25), placed("theater", 30, 26),
  placed("pizzaParlor", 36, 23), placed("petPark", 27, 13), placed("school", 32, 13), placed("mineShack", 37, 14),
  placed("skatePark", 38, 18), placed("surfShop", 38, 26), placed("iceberg", 38, 5),
]

const byType = (a: SavedObject, b: SavedObject) => a.type.localeCompare(b.type)

test("an island from before the beaches keeps its Dock and Cove, moved to the nearest spot on the shore", () => {
  const objects = readSave(beforeTheBeaches([OLD_DOCK, ...OLD_CLASSIC_LAYOUT, OLD_COVE]))
  expect(objects.toSorted(byType)).toEqual(
    [placed("dock", 0, 20, 3), ...OLD_CLASSIC_LAYOUT, placed("cove", 27, 39)].toSorted(byType),
  )
})

/** Whether all four corners of a tile passed a test then, of how far they were beyond the edge of the snow. */
function cornersThen(x: number, z: number, passes: (beyond: number) => boolean): boolean {
  return [x, x + 1].every((cornerX) =>
    [z, z + 1].every((cornerZ) => {
      const [east, south] = [cornerX - GRID_SIZE / 2, cornerZ - GRID_SIZE / 2]
      const angle = Math.atan2(south, east)
      // The coast as it was: the same but for what src/sim/grid.ts now adds in the south-west.
      const oval = 1 / Math.hypot(Math.cos(angle) / 20, Math.sin(angle) / 17)
      const bays =
        0.055 * Math.sin(2 * angle + 0.9) +
        0.07 * Math.sin(3 * angle - 2.6) +
        0.05 * Math.sin(5 * angle + 2.1) +
        0.018 * Math.sin(11 * angle)
      return passes(Math.hypot(east, south) - oval * (1 + bays))
    }),
  )
}
const wasLand = (x: number, z: number) => cornersThen(x, z, (beyond) => beyond < -0.5)
const wasSea = (x: number, z: number) => cornersThen(x, z, (beyond) => beyond > 1.3)

const EVERY_TILE = Array.from({ length: GRID_SIZE ** 2 }, (_, i) => ({
  x: i % GRID_SIZE,
  z: Math.floor(i / GRID_SIZE),
}))

test("everything that was land before the beaches still is, so whatever stood there stays", () => {
  const paths = EVERY_TILE.filter(({ x, z }) => wasLand(x, z)).map(({ x, z }) => placed("path", x, z))
  expect(paths).toHaveLength(950)
  expect(readSave(beforeTheBeaches(paths))).toEqual(paths)
})

test("wherever the iceberg floated before the beaches, there is still sea, so it stays", () => {
  const spots = ([0, 1, 2, 3] as const).flatMap((rotation) => {
    const { width, depth } = footprint("iceberg", rotation)
    return EVERY_TILE.filter(({ x, z }) => x <= GRID_SIZE - width && z <= GRID_SIZE - depth)
      .map(({ x, z }) => placed("iceberg", x, z, rotation))
      .filter((iceberg) =>
        Array.from(tilesUnder("iceberg", iceberg)).every((tile) =>
          wasSea(tile % GRID_SIZE, Math.floor(tile / GRID_SIZE)),
        ),
      )
  })
  expect(spots).toHaveLength(1214)
  for (const iceberg of spots) expect(readSave(beforeTheBeaches([iceberg]))).toEqual([iceberg])
})

test("a Dock that faced the land is turned to face the sea", () => {
  // Keeping its turn, it would face east into the island, and no spot near would do.
  const turnedInland = { ...OLD_DOCK, rotation: 1 }
  expect(readSave(beforeTheBeaches([turnedInland]))).toEqual([{ type: "dock", x: 0, z: 20, rotation: 3 }])
})

test("a Lighthouse that still fits keeps its spot, even when a Dock before it in the file has to move", () => {
  const lighthouse = placed("lighthouse", 23, 8)
  // On its own, this Dock would go to 24, 5, whose back row is on the Lighthouse's tiles.
  const dock = placed("dock", 25, 8, 3)
  expect(readSave(beforeTheBeaches([dock]))).toEqual([placed("dock", 24, 5, 2)])
  expect(readSave(beforeTheBeaches([dock, lighthouse]))).toEqual([lighthouse, placed("dock", 25, 5, 2)])
})

test("two places that both move don't end up on the same tiles", () => {
  const objects = readSave(beforeTheBeaches([OLD_DOCK, { type: "cove", x: 3, z: 16, rotation: 3 }]))
  expect(objects).toEqual([
    { type: "dock", x: 0, z: 20, rotation: 3 },
    { type: "cove", x: 8, z: 7, rotation: 2 },
  ])
  const tiles = objects.flatMap((object) => Array.from(tilesUnder(object.type, object)))
  expect(new Set(tiles).size).toBe(tiles.length)
})

test("a Lighthouse that the wider snow has left too far from the sea moves to the coast, turned as it was", () => {
  // Three tiles in from the edge now, two before.
  const lighthouse = { type: "lighthouse", x: 7, z: 30, rotation: 1 } as const
  expect(suits("lighthouse", lighthouse)).toBe(false)
  expect(readSave(beforeTheBeaches([lighthouse]))).toEqual([{ ...lighthouse, z: 29 }])
})

test("an island from before the beaches loses its Dock if there is nowhere left on the shore for it", () => {
  const paths = EVERY_TILE.filter(({ x, z }) => isLand(x, z)).map(({ x, z }) => placed("path", x, z))
  expect(readSave(beforeTheBeaches([...paths, OLD_DOCK]))).toEqual(paths)
})

test.each([
  ["an igloo in the sea", [{ ...igloo, x: 0, z: 0 }]],
  ["overlapping buildings", [igloo, { ...igloo, x: 13 }]],
  ["two docks", [OLD_DOCK, { ...OLD_DOCK, z: 30 }]],
  ["a dock off the map", [{ ...OLD_DOCK, x: 46 }]],
])("still refuses an island from before the beaches with %s", (_, objects) => {
  expect(() => readSave(beforeTheBeaches(objects))).toThrow(SaveError)
})

test("a save made now has to fit as it is: a Dock away from the shore is refused, not moved", () => {
  expect(() => readSave(save({ objects: [OLD_DOCK] }))).toThrow(SaveError)
})
