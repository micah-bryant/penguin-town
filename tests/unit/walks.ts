import { catalogEntry, isThing, type ThingType } from "../../src/sim/catalog"
import { ahead, PET_DISTANCE } from "../../src/sim/cast"
import { type Hangout, hangoutsAt, type Step } from "../../src/sim/outdoors"
import type { Play, PlaySpot, Thing } from "../../src/sim/layout"
import type { Point3 } from "../../src/sim/plan"
import { type Activity, activityEntry } from "../../src/sim/rooms"
import type { RoomPlan } from "../../src/sim/visitors"
import { overMat, wayThrough } from "../../src/sim/ways"
import { edgePointsOf, trianglesOf } from "./glb"

// What the tests share to check that penguins keep clear of a model as they walk, stand and sit.

/** How tall a penguin is, and how near its middle something may come, in tiles. */
const PENGUIN_HEIGHT = 0.46
const PENGUIN_RADIUS = 0.15
/** Something flat on the ground, such as a rug, may be walked over. */
const UNDERFOOT = 0.02
/** Edges are checked every this far, so a thin string across a path is found between its corners. */
export const STEP = 0.05

type Point = [x: number, up: number, z: number]

export interface At {
  x: number
  y: number
  z: number
}

/** Somewhere a penguin rides, and which way the surface it rides faces there, if not straight up. */
interface Riding extends At {
  normal?: At | undefined
}

/** How far apart two points are, looking from above. */
export const dist = (a: At, b: At) => Math.hypot(a.x - b.x, a.z - b.z)

/** How far a point is from the line between two others, looking from above, and how far along it the nearest is. */
function fromLine(x: number, z: number, a: At, b: At) {
  const [dx, dz] = [b.x - a.x, b.z - a.z]
  const along = Math.max(0, Math.min(1, ((x - a.x) * dx + (z - a.z) * dz) / (dx * dx + dz * dz || 1)))
  return { distance: Math.hypot(x - a.x - along * dx, z - a.z - along * dz), along }
}

/** The points that are inside a penguin somewhere on its way from `a` to `b`, if higher than `above` over its feet. */
export function alongTheWay(points: Point[], a: At, b: At, above = UNDERFOOT) {
  return points.filter(([x, up, z]) => {
    const { distance, along } = fromLine(x, z, a, b)
    const feet = a.y + (b.y - a.y) * along
    return distance < PENGUIN_RADIUS && up > feet + above && up < feet + PENGUIN_HEIGHT
  })
}

/**
 * The points that are inside a penguin somewhere on its ride from `a` to `b`, if higher than `above` over its feet.
 * It leans to stand square on the surface it rides, so it is measured along the way that surface faces, leaning
 * from the way at `a` to the way at `b`, where `alongTheWay` measures straight up.
 */
export function alongTheRide(points: Point[], a: Riding, b: Riding, above = UNDERFOOT) {
  const [from, to] = [a.normal ?? UP, b.normal ?? UP]
  const way = { x: b.x - a.x, y: b.y - a.y, z: b.z - a.z }
  const length = way.x ** 2 + way.y ** 2 + way.z ** 2 || 1
  return points.filter(([x, up, z]) => {
    const along = Math.max(0, Math.min(1, ((x - a.x) * way.x + (up - a.y) * way.y + (z - a.z) * way.z) / length))
    const [normalX, normalY, normalZ] = [
      from.x + (to.x - from.x) * along,
      from.y + (to.y - from.y) * along,
      from.z + (to.z - from.z) * along,
    ]
    const size = Math.hypot(normalX, normalY, normalZ)
    const [dx, dy, dz] = [x - a.x - way.x * along, up - a.y - way.y * along, z - a.z - way.z * along]
    const height = (dx * normalX + dy * normalY + dz * normalZ) / size
    const distance = Math.sqrt(Math.max(0, dx ** 2 + dy ** 2 + dz ** 2 - height ** 2))
    return distance < PENGUIN_RADIUS && height > above && height < PENGUIN_HEIGHT
  })
}

const UP: At = { x: 0, y: 1, z: 0 }

/**
 * Riding a tube or a skateboard, or on its belly, a penguin leans to stand square on the ramp or slope under it. A
 * surfboard rides flat water, which faces straight up, so surfers are checked as walkers are.
 */
export const riding = ({ gait, gear }: Step) =>
  gait === "belly" || (gait !== undefined && (gear === "tube" || gear === "skateboard"))

/** A few of them, rounded, to say where something is in the way. */
export const shown = (points: Point[]) =>
  points.slice(0, 3).map((point) => point.map((each) => Math.round(each * 100) / 100))

/** The points of a model in the way from `a` to `b`, a few at most. */
export const inTheWay = (model: Point[], a: At, b: At, above = UNDERFOOT) => shown(alongTheWay(model, a, b, above))

/** How large something stands on the island beside its model. */
export const sizeOn = (type: ThingType | Play) => (isThing(type) ? catalogEntry(type).size : 1)

/** A place standing in the middle of the island, unturned and as large as it is there. */
export const atTheMiddle = <T extends ThingType | Play>(type: T) => ({ type, x: 0, z: 0, turn: 0, size: sizeOn(type) })

const grown = (points: Point[], size: number) => points.map((point) => point.map((each) => each * size) as Point)

/** Points all over a place standing there, or its Christmas decorations, no further apart than STEP: see edgePointsOf. */
export const standingPoints = (type: ThingType, model: string = type) =>
  grown(edgePointsOf(model, STEP / sizeOn(type)), sizeOn(type))

/** The triangles of a place standing there. */
export const standingTriangles = (type: ThingType) =>
  trianglesOf(type).map((corners) => grown(corners as Point[], sizeOn(type)))

/**
 * Everything penguins do at a place, coming in by each of its ways in turn. A place is entered by the first of its ways
 * that is open, so each time the ways tried so far are closed.
 */
export function hangoutsByEveryWay(thing: Thing | PlaySpot): Hangout[] {
  const closed = new Set<string>()
  const all: Hangout[] = []
  for (;;) {
    const hangouts = hangoutsAt(
      [thing],
      straightFrom((x, z) => !closed.has(`${x},${z}`)),
    )
    const [first] = hangouts
    if (!first || all.some(({ steps }) => JSON.stringify(steps) === JSON.stringify(first.steps))) return all
    // The same way from another tile next to its door is no other way: only the first step onto the place tells.
    if (!all.some(({ steps }) => JSON.stringify(steps[0]) === JSON.stringify(first.steps[0]))) all.push(...hangouts)
    if (!first.door) return all
    closed.add(`${first.door.x},${first.door.z}`)
  }
}

/** A way to a point straight from the nearest tile that is open, for things that nothing is in the way of. */
export const straightFrom =
  (isOpen: (x: number, z: number) => boolean) =>
  (point: { x: number; z: number }): [{ x: number; z: number }] | undefined => {
    const away = [-2, -1, 0, 1, 2]
    const near = away.flatMap((dx) => away.map((dz) => ({ x: Math.round(point.x) + dx, z: Math.round(point.z) + dz })))
    const far = ({ x, z }: { x: number; z: number }) => Math.hypot(x - point.x, z - point.z)
    const [nearest] = near.filter(({ x, z }) => isOpen(x, z)).toSorted((a, b) => far(a) - far(b))
    return nearest && [nearest]
  }

/** The same thing to do, however many penguins are at its place. */
export const anyNumber = (hangout: Hangout): Hangout => ({ ...hangout, place: undefined })

/** Everything there is to do at some things that stand alone, however many penguins are there. */
export const doingAt = (...things: (Thing | PlaySpot)[]) =>
  hangoutsAt(
    things,
    straightFrom(() => true),
  ).map(anyNumber)

/** The steps a penguin goes along, ending where it began if it never leaves; the door's tile, outside, is left off. */
export const pathOf = ({ steps, door }: Hangout) => (door ? steps.slice(0, -1) : [...steps, steps[0]!])

/** These belong to a room too, but go about in it. */
const ERRANDS = new Set<Activity>(["wait", "bellhop", "messenger"])

/**
 * Every straight stretch that somebody may walk in a room, from whichever place to whichever other, in each direction once,
 * but for the last step of a waiter to a guest and of a swimmer to the edge of the pool.
 */
export function stretchesIn(plan: RoomPlan): [Point3, Point3][] {
  const guests = plan.spots
    .filter(({ activity }) => activityEntry(activity).seconds < Infinity || ERRANDS.has(activity))
    .map((spot): Point3 => (spot.activity === "crowsNest" ? plan.rigging![0]! : spot)) // up from there it is a ladder
  const outOfPool = (plan.lanes ?? []).map((lane) => lane[3])
  const others = [plan.lift, plan.backDoor].filter((place) => place !== undefined)
  const places: Point3[] = [plan.aisle[0]!, ...guests, ...outOfPool, ...others]
  // The keeper of the Pet Shop only goes from the counter to beside those pets that it looks after, and back.
  const keeper = plan.spots.filter(({ activity }) => activity === "staff")
  const pets = (plan.petCare ?? []).map(({ x, z, heading }) => ahead({ x, y: 0, z }, heading, PET_DISTANCE))
  // Whoever sells newspapers only goes to the bin, and an editor to the press.
  const { paperBin, paperFeed } = plan
  const errands = plan.spots.flatMap((post) =>
    post.activity === "staff" && paperBin
      ? [[post, paperBin] as const]
      : post.activity === "editor"
        ? [[post, paperFeed!] as const]
        : [],
  )
  // The waiter only goes to the kitchen from its post and to the tables from there.
  const { kitchen } = plan
  const fetches = plan.spots.flatMap((spot): [Point3, Point3][] =>
    kitchen && spot.activity === "wait"
      ? [[spot, kitchen]]
      : kitchen && spot.activity === "eat"
        ? [[kitchen, spot]]
        : [],
  )
  const trips = [
    ...fetches,
    ...errands.flatMap(([post, to]) => [[post, to] as const, [to, post] as const]),
    ...places.flatMap((from) => places.map((to) => [from, to] as const)),
    ...keeper.flatMap((post) => pets.flatMap((pet) => [[post, pet] as const, [pet, post] as const])),
  ]
  const all = new Map<string, [Point3, Point3]>()
  for (const [from, to] of trips) {
    const straight = wayThrough(plan, from, to)
    for (const points of from === plan.aisle[0] ? [straight, overMat(plan, straight)] : [straight]) {
      const way = [from, ...points, to]
      for (const [i, b] of way.slice(1).entries())
        if (dist(way[i]!, b) > 0.01) all.set(named([way[i]!, b]), [way[i]!, b])
    }
  }
  const [before, foot] = plan.ladder ?? []
  if (before && foot) all.set(named([before, foot]), [before, foot])
  return [...all.values()]
}

/** A stretch in words, to say which one it is. */
export const named = (stretch: [Point3, Point3]) =>
  stretch.map(({ x, y, z }) => [x, y, z].map((each) => each.toFixed(2)).join(", ")).join(" to ")
