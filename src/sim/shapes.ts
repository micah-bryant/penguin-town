/** A point on the island: x to the east and z to the south of its middle, in tiles. */
export type Spot = readonly [x: number, z: number]

/** A rectangle on the ground, turned by an angle in degrees: 0 faces south, 90 east. */
export interface Footprint {
  x: number
  z: number
  width: number
  depth: number
  turn: number
}

/** A point as seen from the middle of something: how far to its right and to its front. */
export function seenFrom({ x, z, turn }: { x: number; z: number; turn: number }, [atX, atZ]: Spot): Spot {
  const angle = (turn * Math.PI) / 180
  const [sin, cos] = [Math.sin(angle), Math.cos(angle)]
  const [dx, dz] = [atX - x, atZ - z]
  return [dx * cos - dz * sin, dx * sin + dz * cos]
}

/** How far a point is from a rectangle; 0 inside it. */
export function distanceTo(footprint: Footprint, spot: Spot): number {
  const [right, front] = seenFrom(footprint, spot)
  const { width, depth } = footprint
  return Math.hypot(Math.max(0, Math.abs(right) - width / 2), Math.max(0, Math.abs(front) - depth / 2))
}

/** The least and most x and z of outlines that were asked about. */
const boxes = new WeakMap<readonly Spot[], readonly [west: number, east: number, north: number, south: number]>()

function boxOf(outline: readonly Spot[]) {
  let box = boxes.get(outline)
  if (!box) {
    const [xs, zs] = [outline.map(([x]) => x), outline.map(([, z]) => z)]
    boxes.set(outline, (box = [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)]))
  }
  return box
}

/** Whether a point is inside a closed outline. Asked a great many times as the game starts, so it creates no arrays. */
export function isInside(outline: readonly Spot[], [x, z]: Spot): boolean {
  const [west, east, north, south] = boxOf(outline)
  if (x < west || x > east || z < north || z > south) return false
  let inside = false
  let from = outline.at(-1)!
  for (const to of outline) {
    if (from[1] > z !== to[1] > z && x < from[0] + ((z - from[1]) / (to[1] - from[1])) * (to[0] - from[0]))
      inside = !inside
    from = to
  }
  return inside
}

/** Points along the smooth (Catmull-Rom) curve through others, `per` from each to the next. */
function curve(points: readonly Spot[], isClosed: boolean, per = 6): Spot[] {
  const at = (i: number) => points[isClosed ? (i + points.length) % points.length : clamp(i, 0, points.length - 1)]!
  const stretches = isClosed ? points.length : points.length - 1
  const curved = Array.from({ length: stretches * per }, (_, k): Spot => {
    const [i, t] = [Math.floor(k / per), (k % per) / per]
    const along = (axis: 0 | 1) => {
      const [a, b, c, d] = [at(i - 1)[axis], at(i)[axis], at(i + 1)[axis], at(i + 2)[axis]]
      return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
    }
    return [along(0), along(1)]
  })
  return isClosed ? curved : [...curved, points.at(-1)!]
}

const clamp = (value: number, least: number, most: number) => Math.min(most, Math.max(least, value))

/** Points written as "x,z x,z ...". */
const read = (points: string) => points.split(" ").map((point) => point.split(",").map(Number) as unknown as Spot)

/** A closed outline with straight sides between points written as "x,z x,z ...". */
export const angular = read

/** A smooth closed outline through points written as "x,z x,z ...". */
export const smooth = (points: string) => curve(read(points), true)

/** The outline of a way of some width along points written as "x,z x,z ...", with round ends. */
export function way(points: string, width: number): Spot[] {
  const middle = curve(read(points), false)
  const sideOf = (i: number, side: 1 | -1): Spot => {
    const [[x1, z1], [x2, z2]] = [middle[Math.max(0, i - 1)]!, middle[Math.min(middle.length - 1, i + 1)]!]
    const share = (side * width) / 2 / Math.hypot(x2 - x1, z2 - z1)
    return [middle[i]![0] - (z2 - z1) * share, middle[i]![1] + (x2 - x1) * share]
  }
  const end = (i: number, from: Spot): Spot[] => {
    const [x, z] = middle[i]!
    const start = Math.atan2(from[1] - z, from[0] - x)
    return [1, 2, 3].map((k) => {
      const angle = start - (k * Math.PI) / 4
      return [x + (Math.cos(angle) * width) / 2, z + (Math.sin(angle) * width) / 2]
    })
  }
  const [there, back] = [middle.map((_, i) => sideOf(i, 1)), middle.map((_, i) => sideOf(i, -1)).toReversed()]
  return [...there, ...end(middle.length - 1, there.at(-1)!), ...back, ...end(0, back.at(-1)!)]
}

/** A circle, or an oval that is `across` from north to south. */
export function round([x, z]: Spot, radius: number, across = radius): Spot[] {
  return Array.from({ length: 32 }, (_, k) => {
    const angle = (k * Math.PI) / 16
    return [x + Math.cos(angle) * radius, z + Math.sin(angle) * across]
  })
}

/** An outline drawn in on every side. */
export function inset(outline: readonly Spot[], by: number): Spot[] {
  const middle = signedArea(outline) > 0 ? 1 : -1
  return outline.map(([x, z], i) => {
    const [x1, z1] = outline[(i + outline.length - 1) % outline.length]!
    const [x2, z2] = outline[(i + 1) % outline.length]!
    const share = (middle * by) / (Math.hypot(x2 - x1, z2 - z1) || 1)
    return [x - (z2 - z1) * share, z + (x2 - x1) * share]
  })
}

/** More than nothing for an outline that goes round one way, and less for the other. */
export const signedArea = (outline: readonly Spot[]) =>
  outline.reduce((sum, [x, z], i) => {
    const [x2, z2] = outline[(i + 1) % outline.length]!
    return sum + x * z2 - x2 * z
  }, 0)
