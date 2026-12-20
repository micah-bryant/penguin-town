import { expect, test, vi } from "vitest"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { CLASSIC_LAYOUT } from "../../src/sim/classicLayout"
import { readSave, SaveError, writeSave } from "../../src/sim/save"
import { Island } from "../../src/sim/state"

const igloo = { type: "igloo", x: 12, z: 12, rotation: 0, level: 1 }
const save = (changes: object = {}) => JSON.stringify({ version: 2, coins: 10, objects: [igloo], ...changes })

test("an island survives being saved and loaded", () => {
  const island = new Island()
  island.place("coffeeShop", { x: 12, z: 12, rotation: 3 })
  island.upgrade(island.objectAt(12, 12)!.id)
  island.place("path", { x: 16, z: 20, rotation: 0 })
  island.advance(12.34)

  const copy = new Island()
  copy.place("igloo", { x: 12, z: 12, rotation: 0 }) // must be gone afterwards
  copy.load(readSave(writeSave(island)))
  expect(writeSave(copy)).toBe(writeSave(island))
  expect(copy.summary).toEqual(island.summary)
  expect(copy.objectAt(12, 12)).toMatchObject({ type: "coffeeShop", rotation: 3, level: 2 })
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
  island.reset()
  expect([...island.objects]).toEqual([])
  expect(island.coins).toBe(500)
  expect(changed).toHaveBeenCalledOnce()
})

test.each([
  ["nothing", ""],
  ["not JSON", "hello"],
  ["null", "null"],
  ["a list", "[]"],
  ["no version", save({ version: undefined })],
  ["an older version", save({ version: 1 })],
  ["a later version", save({ version: 3 })],
  ["no objects", save({ objects: undefined })],
  ["objects that aren't a list", save({ objects: { length: 1 } })],
  ["coins as text", save({ coins: "10" })],
  ["negative coins", save({ coins: -1 })],
  ["missing coins", save({ coins: null })],
  ["endless coins", `{"version":2,"coins":1e999,"objects":[]}`],
  ["an empty object", save({ objects: [null] })],
  ["an unknown building", save({ objects: [{ ...igloo, type: "castle" }] })],
  ["a built-in property name as a building", save({ objects: [{ ...igloo, type: "constructor" }] })],
  ["a fraction of a tile", save({ objects: [{ ...igloo, x: 1.5 }] })],
  ["a building off the edge", save({ objects: [{ ...igloo, x: 31 }] })],
  [
    "a bench so far away that adding one tile changes nothing",
    save({ objects: [{ ...igloo, type: "bench", x: 2 ** 53 }] }),
  ],
  ["a bench at the end of the universe", save({ objects: [{ ...igloo, type: "bench", z: 1e308 }] })],
  ["a building before the edge", save({ objects: [{ ...igloo, z: -1 }] })],
  ["a bad rotation", save({ objects: [{ ...igloo, rotation: 4 }] })],
  ["a bad level", save({ objects: [{ ...igloo, level: 4 }] })],
  ["an upgraded decoration", save({ objects: [{ ...igloo, type: "bench", level: 2 }] })],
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
  ["an upgraded park", save({ objects: [{ ...igloo, type: "petPark", level: 2 }] })],
  ["overlapping buildings", save({ objects: [igloo, { ...igloo, x: 13 }] })],
])("refuses %s", (_, text) => {
  expect(() => readSave(text)).toThrow(SaveError)
})

test("the richest island can still be saved and loaded", () => {
  const island = new Island()
  island.load(readSave(save({ coins: 1e15, objects: [{ ...igloo, type: "coffeeShop" }] })))
  island.advance(3600)
  island.sell(island.objectAt(12, 12)!.id)
  expect(readSave(writeSave(island)).coins).toBe(1e15)
})

test("ignores extra fields instead of keeping them", () => {
  const { objects } = readSave(save({ objects: [{ ...igloo, html: "<img>" }], ["__proto__"]: { a: 1 } }))
  expect(objects).toEqual([igloo])
})

test("the classic layout is a valid island with every building and place on it", () => {
  const island = { coins: 0, objects: CLASSIC_LAYOUT }
  expect(readSave(writeSave(island))).toEqual(island)
  const sights = OBJECT_TYPES.filter((type) => catalogEntry(type).kind !== "decoration")
  expect(new Set(CLASSIC_LAYOUT.map(({ type }) => type))).toEqual(new Set(sights))
})
