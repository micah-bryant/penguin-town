import { expect, test } from "vitest"
import { REACH } from "../../src/life"
import { catalogEntry, isThing, THING_TYPES } from "../../src/sim/catalog"
import { BEACH, beyondSnow, SEA_LEVEL } from "../../src/sim/coast"
import { hangoutsAt } from "../../src/sim/outdoors"
import { seenFrom, type Spot } from "../../src/sim/shapes"
import { BANKS, PLAY_SPOTS, type PlaySpot, type Thing } from "../../src/sim/layout"
import { doingAt } from "./walks"
import { distanceFrom, heightAt, isOnBank, isOpen, TOWN, wayTo } from "../../src/sim/town"

// The island is laid out by hand, so these find what the eye could miss.

const spotName = ({ type, x, z }: Thing | PlaySpot) => `${type} at ${x.toFixed(1)}, ${z.toFixed(1)}`
const nameOf = (thing: Thing) => spotName(thing)

/** Points all over the ground a thing takes, seen from above; `share` leaves out its rim. */
function pointsOn({ type, x, z, turn, size }: Thing, share = 1): Spot[] {
  const { width, depth } = catalogEntry(type)
  const angle = (turn * Math.PI) / 180
  const [sin, cos] = [Math.sin(angle), Math.cos(angle)]
  const across = [-0.5, -0.25, 0, 0.25, 0.5]
  return across.flatMap((a) =>
    across.map((b): Spot => {
      const [right, front] = [a * width * size * share, b * depth * size * share]
      return [x + right * cos + front * sin, z - right * sin + front * cos]
    }),
  )
}

/** What stands by the shore or in the sea; the Dojo is on a rock there. */
const SHORE = new Set(["dock", "cove", "iceberg", "beachRocks", "seaStack", "flatRocks", "dojoIsle", "dojo", "ship"])

test("every building and place stands on the island once, and only igloos more often", () => {
  const standing = TOWN.map(({ type }) => type).filter((type) => catalogEntry(type).kind !== "prop")
  const all = THING_TYPES.filter((type) => catalogEntry(type).kind !== "prop")
  expect(new Set(standing)).toEqual(new Set(all))
  expect(standing.filter((type) => type !== "igloo")).toHaveLength(all.length - 1)
})

test("everything stands on the snow, and the iceberg in the sea", () => {
  for (const thing of TOWN.filter(({ type }) => !SHORE.has(type)))
    for (const spot of pointsOn(thing)) expect(beyondSnow(...spot), nameOf(thing)).toBeLessThan(0)
  const iceberg = TOWN.find(({ type }) => type === "iceberg")!
  for (const spot of pointsOn(iceberg)) expect(beyondSnow(...spot)).toBeGreaterThan(1)
})

test("the banks lie on the snow, not over the shore", () => {
  const over = BANKS.flatMap(({ outline }) => outline).filter((spot) => beyondSnow(...spot) > -0.2)
  expect(over).toEqual([])
})

/** How high the ground is so far beyond the edge of the snow: down the beach, and on under the sea. */
function beachHeight(out: number): number {
  if (out <= 0) return 0
  const k = BEACH.findIndex(([ring]) => out < ring)
  if (k < 0) return -Infinity
  const [[a, up], [b, down]] = [BEACH[k - 1]!, BEACH[k]!]
  return up + ((down - up) * (out - a)) / (b - a)
}

test.each(["dock", "cove"] as const)("at the %s, penguins on the ground keep to the island's own shore", (type) => {
  const places = hangoutsAt(
    TOWN.filter((thing) => thing.type === type),
    wayTo,
  )
  // Walking on the snow, or on a board down the beach and over the sea; not on the pier or a log, nor in the boat.
  const low = places.flatMap(({ steps }) => steps).filter(({ y, gait }) => y === 0 || (y < 0 && gait === "board"))
  expect(low.length).toBeGreaterThan(10)
  for (const { x, y, z } of low)
    expect(
      Math.abs(y - Math.max(SEA_LEVEL, beachHeight(beyondSnow(x, z)))),
      `${x.toFixed(2)}, ${y}, ${z.toFixed(2)}`,
    ).toBeLessThan(0.12)
})

test("the Dojo stands on its rock, behind the courtyard, and nothing else is on top of anything", () => {
  expect(TOWN.filter(({ up }) => up !== undefined).map(({ type }) => type)).toEqual(["dojo"])
  const [isle, dojo] = ["dojoIsle", "dojo"].map((type) => TOWN.find((thing) => thing.type === type)!)
  const [right, front] = seenFrom(isle!, [dojo!.x, dojo!.z])
  // As DOJO and COURT in blender/models/dojoIsle.py.
  expect([right, front, dojo!.up].map((each) => each! / isle!.size)).toEqual(
    [0, -3.35, 1.03].map((each) => expect.closeTo(each)),
  )
  expect(dojo!.size).toBe(isle!.size)
  expect(dojo!.turn).toBe(isle!.turn)
})

test("nothing stands in anything else, but for pines, which may touch each other", () => {
  const crossing: string[] = []
  const onTheGround = TOWN.filter(({ up }) => up === undefined)
  for (const [i, one] of onTheGround.entries())
    for (const other of onTheGround.slice(i + 1).filter(({ type }) => type !== "pineTree" || one.type !== "pineTree"))
      if (
        pointsOn(one, 0.96).some((spot) => distanceFrom(other, spot) === 0) ||
        pointsOn(other, 0.96).some((spot) => distanceFrom(one, spot) === 0)
      )
        crossing.push(`${nameOf(one)} and ${nameOf(other)}`)
  expect(crossing).toEqual([])
})

const ACROSS = 2 * REACH + 1
const TILES = Array.from({ length: ACROSS ** 2 }, (_, i): Spot => [
  (i % ACROSS) - REACH,
  Math.floor(i / ACROSS) - REACH,
])
const OPEN = TILES.filter((tile) => isOpen(...tile))

const ON_ANOTHER = new Set(["dojo", "surfShop"])

test("penguins have most of the island to walk on, and get to every building's front", () => {
  expect(OPEN.length).toBeGreaterThan(400)
  // Also round the bays behind Sled Mountain.
  expect(OPEN.filter(([x, z]) => x < -16 && z < -7).length).toBeGreaterThan(25)
  // The Dojo's front is over the walkway and the Surf Shop's on the Cove's deck, where only penguins at those go.
  for (const thing of TOWN.filter(({ type }) => catalogEntry(type).kind === "building" && !ON_ANOTHER.has(type))) {
    const angle = (thing.turn * Math.PI) / 180
    const ahead = (catalogEntry(thing.type).depth / 2) * thing.size + 1
    const [frontX, frontZ] = [thing.x + ahead * Math.sin(angle), thing.z + ahead * Math.cos(angle)]
    const near = OPEN.some(([x, z]) => Math.hypot(x - frontX, z - frontZ) < 1.2)
    expect(near, `the front of the ${nameOf(thing)}`).toBe(true)
  }
})

/** Everything that penguins do something at, each with that: buildings and places, props, and spots on the bare snow. */
const DOING = [...TOWN, ...PLAY_SPOTS]
  .filter((thing) => doingAt(thing).length > 0)
  .map((thing) => ({ thing, name: spotName(thing), hangouts: hangoutsAt([thing], wayTo) }))

test("there is a way for penguins to everything they do outdoors, past nothing in the way", () => {
  const blocked: string[] = []
  for (const { thing, name, hangouts } of DOING) {
    if (hangouts.length === 0) blocked.push(`${name}: no way in`)
    const others = TOWN.filter((each) => each !== thing && !catalogEntry(each.type).flat)
    const isBuilt = isThing(thing.type) && catalogEntry(thing.type).kind !== "prop"
    for (const { key, door, steps } of hangouts) {
      if (!door) continue // the iceberg, which penguins never leave
      expect(isOpen(door.x, door.z), key).toBe(true)
      // On the ground of a building or place nothing else stands, so only the way in to it needs looking at.
      const path = isBuilt ? [{ ...door, y: 0 }, steps[0]!] : [{ ...door, y: 0 }, ...steps]
      for (const [i, from] of path.slice(0, -1).entries()) {
        const to = path[i + 1]!
        for (let share = 0; share <= 1; share += 0.2) {
          const spot: Spot = [from.x + (to.x - from.x) * share, from.z + (to.z - from.z) * share]
          for (const other of others)
            if (distanceFrom(other, spot) < 0.17) blocked.push(`${name}, step ${i}: ${nameOf(other)}`)
        }
      }
    }
  }
  expect([...new Set(blocked)]).toEqual([])
})

test("on the bare snow and off its edge, penguins are on the ground, or swim where there is water enough", () => {
  const wrong: string[] = []
  for (const { thing, name, hangouts } of DOING.filter(({ thing: { type } }) => !isThing(type)))
    for (const [i, { x, y, z, gait }] of hangouts.flatMap(({ steps }) => steps).entries()) {
      const out = beyondSnow(x, z)
      const [isLeaping, isInSea] = [y > SEA_LEVEL + 0.01, thing.type === "swim"]
      const isRight =
        gait === "swim"
          ? isLeaping || beachHeight(out) < SEA_LEVEL - 0.1
          : isInSea
            ? Math.abs(y - beachHeight(out)) < 0.09
            : out < 0 && Math.abs(y - heightAt(x, z)) < 1e-6
      if (!isRight) wrong.push(`${name}, step ${i}, ${out.toFixed(2)} out, ${y.toFixed(2)} high`)
    }
  expect(wrong).toEqual([])
})

test("everything on a terrace stands on it with all of its ground, not half on the steps", () => {
  const uneven = TOWN.filter(({ type }) => !catalogEntry(type).inBank && type !== "pineTree").flatMap((thing) => {
    const heights = new Set(pointsOn(thing).map((spot) => (isOnBank(...spot) ? 0 : heightAt(...spot))))
    return heights.size > 1 ? [nameOf(thing)] : []
  })
  expect(uneven).toEqual([])
})

test("whatever penguins do something at is as large as its kind, which is how large it is tested by itself", () => {
  const resized = DOING.filter(
    ({ thing }) => isThing(thing.type) && (thing as Thing).size !== catalogEntry(thing.type).size,
  )
  expect(resized.map(({ name }) => name)).toEqual([])
})

test("penguins never wade through a bank, or stroll over what is being made in the snow", () => {
  const sunk = DOING.filter(({ thing }) => thing.type !== "snowSlide").flatMap(({ name, hangouts }) =>
    hangouts.flatMap(({ steps }) =>
      steps.slice(1).flatMap((to, i) => {
        const from = steps[i]!
        return [0, 0.25, 0.5, 0.75, 1]
          .map((share) => ({
            x: from.x + (to.x - from.x) * share,
            y: from.y + (to.y - from.y) * share,
            z: from.z + (to.z - from.z) * share,
          }))
          .filter(({ x, y, z }) => y >= 0 && isOnBank(x, z) && y < heightAt(x, z))
          .map(({ x, z }) => `${name}: ${x.toFixed(2)}, ${z.toFixed(2)}`)
      }),
    ),
  )
  expect([...new Set(sunk)]).toEqual([])
  for (const [x, z] of OPEN) {
    expect(isOnBank(x, z), `a bank at ${x}, ${z}`).toBe(false)
    for (const [type, clear] of [
      ["snowAngel", 0.75],
      ["snowball", 1.05],
    ] as const)
      for (const spot of PLAY_SPOTS.filter((each) => each.type === type))
        expect(Math.hypot(x - spot.x, z - spot.z), `from ${x}, ${z} to the ${spotName(spot)}`).toBeGreaterThan(clear)
  }
})

test("on their way round to the steps of a slide, penguins walk on the bank it is in, not in it", () => {
  for (const { thing, name, hangouts } of DOING.filter(({ thing: { type } }) => type === "snowSlide"))
    for (const { x, y, z, gait } of hangouts.flatMap(({ steps }) => steps)) {
      if (gait || distanceFrom(thing as Thing, [x, z]) === 0) continue
      // Its side slopes, so near its edge they are somewhere in between.
      const around = [-0.3, 0, 0.3].flatMap((dx) => [-0.3, 0, 0.3].map((dz) => heightAt(x + dx, z + dz)))
      expect(y, `${name}: ${x.toFixed(1)}, ${z.toFixed(1)}`).toBeGreaterThanOrEqual(Math.min(...around))
      expect(y, `${name}: ${x.toFixed(1)}, ${z.toFixed(1)}`).toBeLessThanOrEqual(Math.max(...around))
    }
})

test("penguins walking from tile to tile come no nearer to anything than they are wide", () => {
  // Halfway between two open tiles is the farthest they get from where isOpen looked.
  for (const [x, z] of OPEN) {
    for (const [toX, toZ] of [
      [x + 1, z],
      [x, z + 1],
    ] as const) {
      if (!isOpen(toX, toZ)) continue
      const middle: Spot = [(x + toX) / 2, (z + toZ) / 2]
      for (const thing of TOWN.filter(({ type }) => !catalogEntry(type).flat))
        expect(distanceFrom(thing, middle), nameOf(thing)).toBeGreaterThan(0.17)
    }
  }
})
