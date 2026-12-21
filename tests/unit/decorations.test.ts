import { existsSync } from "node:fs"
import { expect, test } from "vitest"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { hangoutsAt } from "../../src/sim/outdoors"
import { type Activity, activityEntry, GAMES, type RoomName, ROOMS } from "../../src/sim/rooms"
import { readGlb, edgePointsOf } from "./glb"

// Christmas decorations go round the places penguins use: never where one walks, stands or sits.

/** How tall a penguin is, and how near its middle a decoration may come, in tiles. */
const PENGUIN_HEIGHT = 0.46
const PENGUIN_RADIUS = 0.15
/** Decorations flat on the ground, such as a rug, may be walked over. */
const UNDERFOOT = 0.02
/** A room's rugs and trim, up to this high, aren't furniture that penguins already walk through. */
const RUG = 0.05
/** A decoration this near furniture that penguins already walk through, in tiles, adds nothing to it. */
const BESIDE = 0.2

type Point = [x: number, up: number, z: number]

interface At {
  x: number
  y: number
  z: number
}

/** How far apart two points are, looking from above. */
const dist = (a: At, b: At) => Math.hypot(a.x - b.x, a.z - b.z)

/** How far a point is from the line between two others, looking from above, and how far along it the nearest is. */
function fromLine(x: number, z: number, a: At, b: At) {
  const [dx, dz] = [b.x - a.x, b.z - a.z]
  const along = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / (dx * dx + dz * dz || 1)))
  return { distance: Math.hypot(x - a.x - along * dx, z - a.z - along * dz), along }
}

/** The points that are inside a penguin somewhere on its way from `a` to `b`, if higher than `above` over its feet. */
function alongTheWay(points: Point[], a: At, b: At, above = UNDERFOOT) {
  return points.filter(([x, up, z]) => {
    const { distance, along } = fromLine(x, z, a, b)
    const feet = a.y + (b.y - a.y) * along
    return distance < PENGUIN_RADIUS && up > feet + above && up < feet + PENGUIN_HEIGHT
  })
}

/** A few of them, rounded, to say where a decoration is in the way. */
const shown = (points: Point[]) => points.slice(0, 3).map((point) => point.map((each) => Math.round(each * 100) / 100))

/** The points of a decoration in the way from `a` to `b`, a few at most. */
const inTheWay = (decoration: Point[], a: At, b: At) => shown(alongTheWay(decoration, a, b))

/** Edges are checked every this far, so a thin string across a path is found between its corners. */
const STEP = 0.05

const PLACES = OBJECT_TYPES.filter((type) => existsSync(`src/models/holiday/${type}.glb`))

test.each(PLACES)("penguins at the %s never walk into its Christmas decorations", (type) => {
  const { width, depth } = catalogEntry(type)
  // Placed so that its middle is at 0, where the model's is: then the island's x and z are the model's.
  const object = { id: 1, type, x: 0.5 - width / 2, z: 0.5 - depth / 2, rotation: 0 as const }
  const surface = edgePointsOf(`holiday/${type}`, STEP)
  // Every way in, one at a time: a place is entered by the first of its ways that is open.
  const doors: string[] = []
  hangoutsAt([object], (x, z) => (doors.push(`${x},${z}`), false))
  const ways = doors.length > 0 ? doors.map((door) => (x: number, z: number) => `${x},${z}` === door) : [() => true]
  for (const isOpen of ways)
    for (const { steps, door } of hangoutsAt([object], isOpen)) {
      const path = door ? steps.slice(0, -1) : [...steps, steps[0]!] // the last step is the door's tile, outside it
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
