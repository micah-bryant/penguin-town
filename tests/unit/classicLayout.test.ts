import { expect, test } from "vitest"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { CLASSIC_LAYOUT, SMALL_THINGS } from "../../src/sim/classicLayout"
import { footprint, GRID_SIZE, isLand } from "../../src/sim/grid"
import { readSave, writeSave } from "../../src/sim/save"
import { Island } from "../../src/sim/state"

function classicIsland() {
  const island = new Island()
  island.load(CLASSIC_LAYOUT)
  return island
}

test("the classic layout is a valid island with every building and place on it, and only the igloo more than once", () => {
  expect(readSave(writeSave(CLASSIC_LAYOUT))).toEqual(CLASSIC_LAYOUT)
  const sights = CLASSIC_LAYOUT.map(({ type }) => type).filter((type) => catalogEntry(type).kind !== "decoration")
  const once = OBJECT_TYPES.filter((type) => catalogEntry(type).kind !== "decoration" && type !== "igloo")
  expect(sights.filter((type) => type !== "igloo").toSorted()).toEqual(once.toSorted())
  expect(sights).toContain("igloo")
})

test("the map of the classic layout's small things has a # just where something else stands", () => {
  const island = classicIsland()
  const signs = Array.from({ length: GRID_SIZE }, (_, z) =>
    Array.from({ length: GRID_SIZE }, (__, x) => {
      const type = island.objectAt(x, z)?.type
      if (!type) return "."
      return { pineTree: "^", path: "=", lampPost: "!" }[type as string] ?? "#"
    }).join(""),
  )
  expect(SMALL_THINGS.trim().split("\n")).toEqual(signs)
})

test("in the classic layout penguins can walk to every door, and nowhere is walled off", () => {
  const island = classicIsland()
  const isOpen = (x: number, z: number) => isLand(x, z) && ["path", undefined].includes(island.objectAt(x, z)?.type)
  const open = Array.from({ length: GRID_SIZE ** 2 }, (_, i) => ({ x: i % GRID_SIZE, z: Math.floor(i / GRID_SIZE) }))
    .filter(({ x, z }) => isOpen(x, z))
    .map(({ x, z }) => `${x},${z}`)

  const reached = new Set([open[0]!])
  for (const tile of reached) {
    const [x, z] = tile.split(",").map(Number) as [number, number]
    for (const [nextX, nextZ] of [
      [x + 1, z],
      [x - 1, z],
      [x, z + 1],
      [x, z - 1],
    ] as const)
      if (isOpen(nextX, nextZ)) reached.add(`${nextX},${nextZ}`)
  }
  expect(open.filter((tile) => !reached.has(tile))).toEqual([])

  // Doors aren't all in the middle, so everything along the front of a building is kept clear. Only the Surf Shop has a
  // corner against the Cove, whose beach it opens onto.
  for (const { type, x, z, rotation } of CLASSIC_LAYOUT.filter((each) => catalogEntry(each.type).kind === "building")) {
    const { width, depth } = footprint(type, rotation)
    const alongX = Array.from({ length: width }, (_, i) => x + i)
    const alongZ = Array.from({ length: depth }, (_, i) => z + i)
    const front = [
      alongX.map((tile) => `${tile},${z + depth}`),
      alongZ.map((tile) => `${x + width},${tile}`),
      alongX.map((tile) => `${tile},${z - 1}`),
      alongZ.map((tile) => `${x - 1},${tile}`),
    ][rotation]!
    const blocked = front.filter((tile) => !reached.has(tile))
    expect(blocked, `${type} at ${x},${z}`).toEqual(type === "surfShop" ? ["42,22"] : [])
  }
})
