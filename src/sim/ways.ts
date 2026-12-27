import type { Point3 } from "./plan"

// How penguins get about in a room: along its aisle, around tables, and by the stairs of a stage.

type Table = Point3 & { radius: number }

/** What there is to walk along, up and around. */
export interface Floor {
  /** The line penguins walk along. It starts out of sight, beyond the door, and may end in a ring, where it comes to a point again.
   * Where the ring goes up or down there is an escalator, which only goes the way the ring does. */
  aisle: Point3[]
  /** What is round and in the way, which they walk around. */
  tables?: Table[]
  /** The ways up onto a stage, each from the floor to its top, and those that lead off the aisle on the same floor. */
  stairs?: Point3[][]
  /** The mat beside the front door, where those who come in shake off the snow. */
  mat?: Point3 & { heading: number }
  /** A second way in and out: where one steps up to it, its foot, and its top, which is out of sight. */
  ladder?: Point3[]
}

/** The way in, over the mat instead of past it. */
export const overMat = ({ aisle, mat }: Floor, way: Point3[]): Point3[] =>
  mat ? way.map((point) => (point === aisle[2] ? mat : point)) : way

/** How far from the edge of a table penguins walk around it. */
const ROUND_TABLE = 0.4
/** How far a place on a stage may be over or under the top of its stairs. */
const ON_STAGE = 0.2

/** The points to go by from one place to another, or else to the door. */
export function wayThrough({ aisle, tables = [], stairs = [] }: Floor, from: Point3, to?: Point3): Point3[] {
  let [down, up] = [offAisle(aisle, stairs, from), to ? offAisle(aisle, stairs, to) : []]
  const first = aisle.indexOf(nearest(aisle, down[0] ?? from))
  const end = to ? aisle.indexOf(nearest(aisle, up[0] ?? to)) : 0
  let along = alongAisle(aisle, first, end)
  // Between two places on the same way it isn't followed back to the aisle.
  const shared = down.filter((point, i) => up[i] && isSamePlace(point, up[i])).length
  if (shared > 0) [down, along, up] = [down.slice(shared), [down[shared - 1]!], up.slice(shared)]
  const points = [from, ...down.toReversed(), ...along, ...up, ...(to ? [to] : [])]
  const way: Point3[] = []
  for (const [i, point] of points.slice(1).entries()) {
    for (const table of tables) way.push(...around(table, points[i]!, point))
    way.push(point)
  }
  if (to) way.pop()
  return way
}

/** The points of the aisle from one of them to another, the shorter way round if it ends in a ring, but never against an escalator. */
function alongAisle(aisle: Point3[], first: number, end: number): Point3[] {
  const [from, to] = [Math.min(first, end), Math.max(first, end)]
  let points = aisle.slice(from, to + 1)
  const joint = aisle.findIndex((point) => isSamePlace(point, aisle.at(-1)!))
  if (joint < aisle.length - 1 && to > joint) {
    const start = Math.max(from, joint)
    const line = aisle.slice(from, start)
    const [oneWay, otherWay] = [
      aisle.slice(start, to + 1),
      [...aisle.slice(joint, start + 1).toReversed(), ...aisle.slice(to, -1).toReversed()],
    ]
    const [along, against] = first <= end ? [oneWay, otherWay] : [otherWay, oneWay]
    points = [...line, ...(isLevel(against) && lengthOf(against) < lengthOf(along) ? against : along)]
  }
  return first <= end ? points : points.toReversed()
}

export const isSamePlace = (a: Point3, b: Point3) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z) < 0.01

const isLevel = (points: Point3[]) => points.every(({ y }) => Math.abs(y - points[0]!.y) < ON_STAGE)

const lengthOf = (points: Point3[]) =>
  points.slice(1).reduce((sum, { x, z }, i) => sum + Math.hypot(x - points[i]!.x, z - points[i]!.z), 0)

const isFlat = (flight: Point3[]) => isLevel([flight[0]!, flight.at(-1)!])

/** The way from the aisle to a place that is off it: up the stairs of a stage, or as far as is nearest along one on the same floor. */
function offAisle(aisle: Point3[], stairs: Point3[][], place: Point3): Point3[] {
  const flat = stairs.filter(isFlat)
  const steep = stairs.filter((flight) => !isFlat(flight))
  // One that leads by below a stage isn't the way to a place up there.
  const point = nearest([...aisle, ...flat.flat(), ...steep.map((flight) => flight.at(-1)!)], place)
  const way = flat.find((flight) => flight.includes(point))
  if (way) return way.slice(0, way.indexOf(point) + 1)
  return stairsTo(steep, place)
}

/** The stairs up to a place on a stage, by which the way is shortest, or none if it isn't on one. */
function stairsTo(stairs: Point3[][], place: Point3): Point3[] {
  const ways = stairs.filter((flight) => Math.abs(flight.at(-1)!.y - place.y) < ON_STAGE)
  if (ways.length === 0) return []
  const top = nearest(
    ways.map((flight) => flight.at(-1)!),
    place,
  )
  return ways.find((flight) => flight.at(-1) === top)!
}

/** The point by which to go around a table, if it stands in the straight way from one place to another. */
function around({ x, z, radius }: Table, from: Point3, to: Point3): Point3[] {
  const [dx, dz] = [to.x - from.x, to.z - from.z]
  const length = Math.hypot(dx, dz)
  if (length === 0) return []
  const along = ((x - from.x) * dx + (z - from.z) * dz) / length
  /** How far to the side of the way the table's middle is. */
  const aside = ((x - from.x) * dz - (z - from.z) * dx) / length
  if (along < 0 || along > length || Math.abs(aside) > radius) return []
  const far = (radius + ROUND_TABLE) * (aside > 0 ? -1 : 1)
  return [{ x: x + (dz / length) * far, y: to.y, z: z - (dx / length) * far }]
}

/** Height counts three times, so that a place on the same floor is chosen over one right above or below. */
export function nearest<T extends Point3>(places: readonly T[], { x, y, z }: Point3): T {
  const distance = (place: Point3) => Math.hypot(place.x - x, (place.y - y) * 3, place.z - z)
  return places.reduce((best, place) => (distance(place) < distance(best) ? place : best))
}
