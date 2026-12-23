import { existsSync } from "node:fs"
import { expect, test } from "vitest"
import { THING_TYPES } from "../../src/sim/catalog"
import { GAMES, type RoomName, ROOMS } from "../../src/sim/rooms"
import { OTHER_MARKS } from "../../src/sim/visitors"
import { readGlb, edgePointsOf } from "./glb"
import {
  type At,
  alongTheWay,
  atTheMiddle,
  dist,
  hangoutsByEveryWay,
  inTheWay,
  pathOf,
  shown,
  standingPoints,
  STEP,
} from "./walks"

// Christmas decorations go round the places penguins use: never where one walks, stands or sits.

/** A room's rugs and trim, up to this high, aren't furniture that penguins already walk through. */
const RUG = 0.05
/** A decoration this near furniture that penguins already walk through, in tiles, adds nothing to it. */
const BESIDE = 0.2

const PLACES = THING_TYPES.filter((type) => existsSync(`src/models/holiday/${type}.glb`))

test.each(PLACES)("penguins at the %s never walk into its Christmas decorations", (type) => {
  const surface = standingPoints(type, `holiday/${type}`)
  for (const hangout of hangoutsByEveryWay(atTheMiddle(type))) {
    const path = pathOf(hangout)
    for (const [i, a] of path.slice(0, -1).entries()) {
      const b = path[i + 1]!
      expect(inTheWay(surface, a, b), `${type}: (${a.x}, ${a.y}, ${a.z}) to (${b.x}, ${b.y}, ${b.z})`).toEqual([])
    }
  }
})

const ROOMS_DECORATED = (Object.keys(ROOMS) as RoomName[]).filter((room) =>
  existsSync(`src/models/holiday/rooms/${room}.glb`),
)

test.each(ROOMS_DECORATED)("penguins in the %s never walk or stand in its Christmas decorations", (room) => {
  const surface = edgePointsOf(`holiday/rooms/${room}`, STEP)
  const marks: Record<string, At[]> = {}
  const flights: Record<string, At[]> = {}
  for (const { name, translation: [x, y, z] = [0, 0, 0] } of readGlb(`rooms/${room}`).gltf.nodes) {
    const [, kind, stairs] = name.match(/^([a-zA-Z]+)(?:_([a-z]+))?-\d+$/) ?? []
    if (stairs && kind === "stairs") (flights[stairs] ??= []).push({ x: x!, y: y!, z: z! })
    else if (kind && !stairs) (marks[kind] ??= []).push({ x: x!, y: y!, z: z! })
  }
  const { aisle = [], ...spots } = marks
  const stairs = Object.values(flights)
  const nearest = (points: At[], to: At) => {
    if (points.length === 0) throw new Error(`${room}: no aisle`)
    return points.reduce((best, each) => (dist(each, to) < dist(best, to) ? each : best))
  }
  // Where penguins stand, and the ways they come to it.
  const spotsAt: [At, string][] = []
  const ways: [At, At, string][] = aisle.slice(0, -1).map((a, i) => [a, aisle[i + 1]!, `aisle ${i} to ${i + 1}`])
  for (const flight of stairs) {
    const path = [nearest(aisle, flight[0]!), ...flight]
    ways.push(...path.slice(0, -1).map((a, i): [At, At, string] => [a, path[i + 1]!, `stairs ${i}`]))
  }
  for (const [kind, all] of Object.entries(spots)) {
    if (kind in GAMES || OTHER_MARKS.includes(kind)) continue // no penguin stands there
    for (const [i, spot] of all.entries()) {
      spotsAt.push([spot, `${kind} ${i}`])
      // From the nearest point of the aisle, or on a stage from the top of its stairs.
      const tops = stairs.map((flight) => flight.at(-1)!).filter(({ y }) => Math.abs(y - spot.y) < 0.2)
      ways.push([nearest(tops.length > 0 ? tops : aisle, spot), spot, `to ${kind} ${i}`])
    }
  }
  // Penguins walk these straight lines even where the room's own furniture stands, such as a counter before a till or
  // the seat they are going to. A decoration right beside such furniture adds nothing to that, so it is let off.
  const furniture = edgePointsOf(`rooms/${room}`, STEP)
  const added = (a: At, b: At) => {
    const already = alongTheWay(furniture, a, b, RUG)
    return alongTheWay(surface, a, b).filter(
      ([x, , z]) => !already.some(([fx, , fz]) => Math.hypot(x - fx, z - fz) < BESIDE),
    )
  }
  const blocked = [
    ...spotsAt.map(([spot, where]) => ({ way: `at ${where}`, at: inTheWay(surface, spot, spot) })),
    ...ways.map(([a, b, way]) => ({ way, at: shown(added(a, b)) })),
  ].filter(({ at }) => at.length > 0)
  expect(blocked).toEqual([])
})
