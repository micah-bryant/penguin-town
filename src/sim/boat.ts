import { SEA_LEVEL } from "./coast"
import type { Thing } from "./layout"
import { islandPoints, type Point, type Point3 } from "./plan"

// The Dock's speedboat, which goes out on the sea with a penguin on a tube behind it. Where it goes is written as seen
// from the Dock, like the plans of what penguins do there: x to the right, y toward the back, in tiles.

/** Something afloat: where it is, the way its bow points, and how far it leans to its right and lifts its bow. */
export interface Craft extends Point3 {
  heading: number
  lean: number
  lift: number
}

/** How things are at one moment of a ride. */
export interface Moment {
  boat: Craft
  tube: Craft
  /** How many tiles a second the boat goes forward; less than nothing when it backs out. */
  speed: number
}

/** Where the boat lies at the pier, BOAT in blender/models/dock.py, with its bow to the shore; and the tube. */
export const BERTH: Point = [-2.28, -2.1]
export const TUBE_PLACE: Point = [-0.05, -2.5]
/** How high the boat's keel is, and the bottom of the tube. */
const KEEL = SEA_LEVEL - 0.12
const TUBE_BOTTOM = SEA_LEVEL - 0.05
/** Where the rope is tied, behind the middle of the boat, and how long it is, to the middle of the tube. */
export const HITCH = 0.85
export const ROPE = 3.1

/** Backward out of its berth, its stern swinging round to the east. */
const OUT: Point[] = [BERTH, [-2.28, -3.1], [-1.8, -4.5], [-0.6, -5.75], [1.1, -5.92]]
/**
 * Then forward: round a wide loop off the west coast, back past the end of the pier, and round again to come in along it.
 * On a wide screen, all of it is in the picture that the game starts with.
 */
const ROUND: Point[] = [
  [1.1, -5.92],
  [-3, -5.5],
  [-6.4, -5.4],
  [-9, -4],
  [-10.1, -1],
  [-10.6, 2],
  [-12.1, 4],
  [-14, 3.2],
  [-14.3, 0.4],
  [-13.2, -2.8],
  [-10.6, -5.2],
  [-7, -6.5],
  [-3.4, -6],
  [0, -6.2],
  [3, -6.6],
  [5.4, -6],
  [5.4, -4.9],
  [3.4, -4.7],
  [0.6, -5.2],
  [-1.5, -4.7],
  [-2.28, -3.4],
  BERTH,
]
/** The speeds it backs out and goes at, and how quickly it gets faster and slower, in tiles and seconds. */
const BACKING = 1.1
const CRUISING = 3.2
const FASTER = 1.3
const SLOWER = 0.8
const SLOWEST = 0.05
/** How quickly it can turn, in radians a second. */
const TURNING = 1.9
/** Seconds that the tube takes from where it ends up to its place at the pier, once the boat lies there. */
const DRIFT = 4
/** The seconds between the moments that are worked out. Those in between are mixed from the two around them. */
const TICK = 1 / 30

type Spot = [x: number, y: number]

/** The point as far beyond another as this one is before it. */
const mirrored = ([x, y]: Point, [byX, byY]: Point): Point => [2 * byX - x, 2 * byY - y]

/** Points close together on a smooth curve through some points, which goes straight at its ends. */
function smooth(points: readonly Point[]): Spot[] {
  const FINE = 40
  const [first, last] = [points[0]!, points.at(-1)!]
  const all = [mirrored(points[1]!, first), ...points, mirrored(points.at(-2)!, last)]
  const curve: Spot[] = [[first[0], first[1]]]
  for (let i = 1; i < all.length - 2; i++)
    for (let k = 1; k <= FINE; k++) {
      const t = k / FINE
      const along = (axis: 0 | 1) => {
        const [a, b, c, d] = [all[i - 1]![axis], all[i]![axis], all[i + 1]![axis], all[i + 2]![axis]]
        return b + (t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))) / 2
      }
      curve.push([along(0), along(1)])
    }
  return curve
}

/** How fast the boat is at each point of a curve: slower in sharp turns, and from standing still to standing still. */
function speedsOn(curve: Spot[], lengths: number[], fastest: number): number[] {
  const ways = curve.slice(1).map(([x, y], i) => headingOf(x - curve[i]![0], y - curve[i]![1]))
  const speeds = curve.map((_, i) => {
    if (i === 0 || i === curve.length - 1) return SLOWEST
    const turning = Math.abs(turnTo(ways[i - 1]!, ways[i]!)) / ((lengths[i + 1]! - lengths[i - 1]!) / 2)
    return Math.min(fastest, TURNING / (turning + 1e-9))
  })
  const reach = (i: number, from: number, change: number) => {
    const far = Math.abs(lengths[i]! - lengths[from]!)
    speeds[i] = Math.min(speeds[i]!, Math.sqrt(speeds[from]! ** 2 + 2 * change * far))
  }
  for (let i = 1; i < curve.length; i++) reach(i, i - 1, FASTER)
  for (let i = curve.length - 2; i >= 0; i--) reach(i, i + 1, SLOWER)
  return speeds
}

/** Where the boat is at each tick, and the way its bow points: from standing still at one end to that at the other. */
function drive(points: readonly Point[], fastest: number, isBacking: boolean) {
  const curve = smooth(points)
  const lengths = [0]
  for (const [i, [x, y]] of curve.slice(1).entries())
    lengths.push(lengths[i]! + Math.hypot(x - curve[i]![0], y - curve[i]![1]))
  const speeds = speedsOn(curve, lengths, fastest)
  const moments: { at: Spot; heading: number; speed: number }[] = []
  let piece = 0
  for (let far = 0; far < lengths.at(-1)!;) {
    while (lengths[piece + 1]! < far) piece++
    const [[x, y], [nextX, nextY]] = [curve[piece]!, curve[piece + 1]!]
    const share = (far - lengths[piece]!) / (lengths[piece + 1]! - lengths[piece]!)
    const speed = speeds[piece]! + (speeds[piece + 1]! - speeds[piece]!) * share
    const [dx, dy] = isBacking ? [x - nextX, y - nextY] : [nextX - x, nextY - y]
    moments.push({
      at: [x + (nextX - x) * share, y + (nextY - y) * share],
      heading: headingOf(dx, dy),
      speed: isBacking ? -speed : speed,
    })
    far += speed * TICK
  }
  return moments
}

/** The way something points, as a penguin's heading: 0 to the front, which is where y goes down. */
const headingOf = (dx: number, dy: number) => Math.atan2(dx, -dy)

/** The way from one heading to another, the short way round. */
const turnTo = (from: number, to: number) => Math.atan2(Math.sin(to - from), Math.cos(to - from))

/** Where the rope is tied to the boat. */
const hitchOf = ({ x, y }: { x: number; y: number }, heading: number): Spot => [
  x - Math.sin(heading) * HITCH,
  y + Math.cos(heading) * HITCH,
]

/** The boat or the tube, seen from the Dock, with its height in `up`. */
type Afloat = Omit<Craft, "z" | "y"> & { y: number; up: number }

/** The whole ride, moment by moment. The tube slides on by itself, and comes along once the rope is tight. */
function sail(): { boat: Afloat; tube: Afloat; speed: number }[] {
  const way = [...drive(OUT, BACKING, true), ...drive(ROUND, CRUISING, false)]
  const wait = Array.from({ length: Math.round(DRIFT / TICK) }, () => ({ ...way.at(-1)!, at: BERTH, speed: 0 }))
  const moments: ReturnType<typeof sail> = []
  let [x, y] = [TUBE_PLACE[0], TUBE_PLACE[1]]
  let [goesX, goesY] = [0, 0]
  let [lean, lift, travelled] = [0, 0, 0]
  let heading = way[0]!.heading
  let left: Spot | undefined
  for (const [i, { at, heading: next, speed }] of [...way, ...wait].entries()) {
    const turning = turnTo(heading, next) / TICK
    heading = next
    const pace = Math.max(0, speed) / CRUISING
    // Into the turn, and its bow up, a moment later than it turns or goes.
    lean += (Math.max(-0.3, Math.min(0.3, -turning * 0.28)) * pace - lean) * TICK * 4
    lift += (0.13 * pace - lift) * TICK * 3
    const boat = { x: at[0], y: at[1], up: KEEL + 0.05 * pace, heading, lean, lift }
    const [tiedX, tiedY] = hitchOf(boat, heading)
    if (i < way.length) {
      const drag = Math.exp(-0.9 * TICK)
      const [wasX, wasY] = [x, y]
      x += goesX * drag * TICK
      y += goesY * drag * TICK
      const far = Math.hypot(x - tiedX, y - tiedY)
      if (far > ROPE) {
        x = tiedX + ((x - tiedX) / far) * ROPE
        y = tiedY + ((y - tiedY) / far) * ROPE
      }
      goesX = (x - wasX) / TICK
      goesY = (y - wasY) / TICK
    } else {
      // Back to its place, beside the pier.
      left ??= [x, y]
      const t = (i - way.length + 1) / wait.length
      const share = t * t * (3 - 2 * t)
      x = left[0] + (TUBE_PLACE[0] - left[0]) * share
      y = left[1] + (TUBE_PLACE[1] - left[1]) * share
    }
    const fast = i < way.length ? Math.hypot(goesX, goesY) : 0
    travelled += fast * TICK
    const quick = Math.min(1, fast / CRUISING) ** 2
    // Over one wave after another, each a little different from the last.
    const hop = Math.max(0, Math.sin(travelled * 2.1) + 0.4 * Math.sin(travelled * 3.7)) * 0.11 * quick
    const tube = { x, y, up: TUBE_BOTTOM + hop, heading: headingOf(tiedX - x, tiedY - y), lean: lean * 0.8, lift: 0 }
    tube.lift = 0.2 * quick
    moments.push({ boat, tube, speed })
  }
  return moments
}

const RIDE = sail()

/** How many seconds a ride takes, from the pier and back. */
export const RIDE_SECONDS = (RIDE.length - 1) * TICK

/** Where the boat and the tube of a Dock are, so many seconds into a ride, or at the pier without one. */
export function rideAt(dock: Thing, seconds = 0): Moment {
  const at = Math.max(0, Math.min(RIDE.length - 1, seconds / TICK))
  const [before, after] = [RIDE[Math.floor(at)]!, RIDE[Math.ceil(at)]!]
  const share = at % 1
  const toIsland = islandPoints(dock)
  const between = (a: Afloat, b: Afloat): Craft => {
    const mix = (key: keyof Afloat) => a[key] + (b[key] - a[key]) * share
    return {
      ...toIsland([mix("x"), mix("y"), mix("up")]),
      heading: a.heading + turnTo(a.heading, b.heading) * share + (dock.turn * Math.PI) / 180,
      lean: mix("lean"),
      lift: mix("lift"),
    }
  }
  return {
    boat: between(before.boat, after.boat),
    tube: between(before.tube, after.tube),
    speed: before.speed + (after.speed - before.speed) * share,
  }
}
