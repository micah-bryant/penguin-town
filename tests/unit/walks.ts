import { catalogEntry, type ObjectType } from "../../src/sim/catalog"
import { type Hangout, hangoutsAt, type Step } from "../../src/sim/outdoors"
import type { PlacedObject } from "../../src/sim/state"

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
 * Riding a tube or a skateboard, a penguin leans to stand square on the ramp or slope under it. A surfboard rides flat
 * water, which faces straight up, so surfers are checked as walkers are.
 */
export const riding = ({ gait, gear }: Step) => gait !== undefined && (gear === "tube" || gear === "skateboard")

/** A few of them, rounded, to say where something is in the way. */
export const shown = (points: Point[]) =>
  points.slice(0, 3).map((point) => point.map((each) => Math.round(each * 100) / 100))

/** The points of a model in the way from `a` to `b`, a few at most. */
export const inTheWay = (model: Point[], a: At, b: At, above = UNDERFOOT) => shown(alongTheWay(model, a, b, above))

/** A place standing with its middle at 0, where its model's is: then the island's x and z are the model's. */
export function atTheMiddle(type: ObjectType): PlacedObject {
  const { width, depth } = catalogEntry(type)
  return { id: 1, type, x: 0.5 - width / 2, z: 0.5 - depth / 2, rotation: 0 }
}

/** The tiles of an object's ways in, in order. With every tile closed, hangoutsAt asks about each way's tile in turn,
 * which lists them all. */
export function waysInto(object: PlacedObject) {
  const tiles: { x: number; z: number }[] = []
  hangoutsAt([object], (x, z) => (tiles.push({ x, z }), false))
  return tiles
}

/** Everything penguins do at an object, coming in by each of its ways in turn: a place is entered by the first of its
 * ways that is open, so each is opened by itself. */
export function hangoutsByEveryWay(object: PlacedObject): Hangout[] {
  const tiles = waysInto(object)
  if (tiles.length === 0) return hangoutsAt([object], () => true)
  return tiles.flatMap((tile) => hangoutsAt([object], (x, z) => x === tile.x && z === tile.z))
}

/** The steps a penguin goes along, ending where it began if it never leaves; the door's tile, outside, is left off. */
export const pathOf = ({ steps, door }: Hangout) => (door ? steps.slice(0, -1) : [...steps, steps[0]!])
