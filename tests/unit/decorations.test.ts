import { existsSync } from "node:fs"
import { expect, test } from "vitest"
import { OBJECT_TYPES } from "../../src/sim/catalog"
import { type Activity, activityEntry, GAMES, type RoomName, ROOMS } from "../../src/sim/rooms"
import { readGlb, edgePointsOf } from "./glb"
import { type At, alongTheWay, atTheMiddle, dist, hangoutsByEveryWay, inTheWay, pathOf, shown, STEP } from "./walks"

// Christmas decorations go round the places penguins use: never where one walks, stands or sits.

/** A room's rugs and trim, up to this high, aren't furniture that penguins already walk through. */
const RUG = 0.05
/** A decoration this near furniture that penguins already walk through, in tiles, adds nothing to it. */
const BESIDE = 0.2

const PLACES = OBJECT_TYPES.filter((type) => existsSync(`src/models/holiday/${type}.glb`))

test.each(PLACES)("penguins at the %s never walk into its Christmas decorations", (type) => {
  const surface = edgePointsOf(`holiday/${type}`, STEP)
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

test.each(ROOMS_DECORATED)("penguins in the %s never walk, glide or stand in its Christmas decorations", (room) => {
  const surface = edgePointsOf(`holiday/rooms/${room}`, STEP)
  const marks: Record<string, At[]> = {}
  for (const { name, translation: [x, y, z] = [0, 0, 0] } of readGlb(`rooms/${room}`).gltf.nodes) {
    const kind = name.match(/^([a-zA-Z]+)-\d+$/)?.[1]
    if (kind) (marks[kind] ??= []).push({ x: x!, y: y!, z: z! })
  }
  const { aisle = [], start: starts = [], ...spots } = marks
  const nearest = (points: At[], to: At) => {
    if (points.length === 0) throw new Error(`${room}: no aisle, or no start for gliding`)
    return points.reduce((best, each) => (dist(each, to) < dist(best, to) ? each : best))
  }
  // Where penguins stand, and the ways they come to it.
  const spotsAt: [At, string][] = []
  const ways: [At, At, string][] = aisle.slice(0, -1).map((a, i) => [a, aisle[i + 1]!, `aisle ${i} to ${i + 1}`])
  for (const [kind, all] of Object.entries(spots)) {
    if (kind in GAMES || kind === "door") continue // nobody stands in a game, or in a doorway to another room
    const { glide, fenced } = activityEntry(kind as Activity)
    for (const [i, spot] of all.entries()) {
      // Walkers come from the nearest point of the aisle; gliders from the nearest start, and skaters on round the rink.
      const from = glide ? nearest(starts, spot) : nearest(aisle, spot)
      spotsAt.push([spot, `${kind} ${i}`])
      ways.push([from, spot, `to ${kind} ${i}`])
      if (fenced) for (const [j, other] of all.entries()) if (j > i) ways.push([spot, other, `${kind} ${i} to ${j}`])
      if (glide) ways.push([nearest(aisle, from), from, `to the start for ${kind} ${i}`])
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
