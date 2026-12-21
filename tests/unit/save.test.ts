import { expect, test, vi } from "vitest"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { CLASSIC_LAYOUT } from "../../src/sim/classicLayout"
import { readSave, SaveError, writeSave } from "../../src/sim/save"
import { Island } from "../../src/sim/state"
import { footprint } from "../../src/sim/grid"

const igloo = { type: "igloo", x: 12, z: 12, rotation: 0 }
const save = (changes: object = {}) => JSON.stringify({ version: 3, objects: [igloo], ...changes })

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
  ["a later version", save({ version: 4 })],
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

test("the classic layout is a valid island with every building and place on it", () => {
  expect(readSave(writeSave(CLASSIC_LAYOUT))).toEqual(CLASSIC_LAYOUT)
  const sights = OBJECT_TYPES.filter((type) => catalogEntry(type).kind !== "decoration")
  expect(new Set(CLASSIC_LAYOUT.map(({ type }) => type).filter((type) => type !== "pineTree"))).toEqual(new Set(sights))
})

test("no two buildings touch in the classic layout", () => {
  const island = new Island()
  island.load(CLASSIC_LAYOUT)
  for (const { type, x, z, rotation } of CLASSIC_LAYOUT.filter((each) => each.type !== "pineTree")) {
    const { width, depth } = footprint(type, rotation)
    const near = new Set<string>()
    for (let dz = -1; dz <= depth; dz++)
      for (let dx = -1; dx <= width; dx++) {
        const other = island.objectAt(x + dx, z + dz)
        if (other && other.type !== "pineTree") near.add(`${other.type} ${other.id}`)
      }
    expect([...near], type).toHaveLength(1) // only itself
  }
})
