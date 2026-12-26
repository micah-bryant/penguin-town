import { currentStep, type Rest, type Together, type Walker } from "./cast"
import type { Thing } from "./layout"
import { islandPoints, type Point, type Point3 } from "./plan"
import { baseOf } from "./town"

// Sled Mountain's chairlift and tow belt, which always run, and the penguins in the chairs. Points and angles are those of
// blender/models/sledMountain.py, and distances along the way of a chair or tube are in tiles.

/** The two wheels, LIFT there: where each stands, how high the cable is, and how far out it runs. */
const [FOOT, TOP] = [
  { x: 2.92, y: -2.35, up: 1.25, reach: 0.45 },
  { x: 1.5, y: 0.9, up: 5.48, reach: 0.32 },
]
/** How much lower the cable hangs halfway. */
const SAG = 0.05
/** How far under the cable a chair's seat is, and how far out from it, as in blender/models/liftChair.py. */
const [DROP, OUT] = [0.84, 0.165]
export const CHAIRS = 8
/** How many tiles a second the cable and the belt go. */
export const CABLE_SPEED = 1.3
export const BELT_SPEED = 0.65
/** The way round a wheel at which penguins sit down, and get off at the top, in degrees: 0 is to the right, 90 the back. */
const [SITS_DOWN, GETS_OFF] = [-40, 154]
/** How many tiles the cable goes while a penguin hops on or off, and how high that takes it. */
const HOP = 0.6 * CABLE_SPEED
const [HOP_ON, HOP_OFF] = [0.45, 0.4]

/** The way of a tube: out of the heap at the foot, up BELT, and into the heap on the summit. */
const [HEAP, BELT_FOOT, BELT_TOP, SUMMIT_HEAP]: [Point, Point, Point, Point] = [
  [2.9, -1.3, 0.02],
  [3.12, -0.5, 0.11],
  [1.54, 2.04, 3.97],
  [0.98, 1.62, 3.87],
]
/** How many bars the belt has. Between every two lies a tube, about as close to the next as in the original. */
const BARS = 10

/** Somewhere along a way: which way that goes there, and how steeply up, in radians. */
export interface Along extends Point3 {
  heading: number
  steep: number
}

/** Fills in what it is like so much of the way from one point to another. */
function mix<Place extends Along>(a: Along, b: Along, share: number, out: Place): Place {
  out.x = a.x + (b.x - a.x) * share
  out.y = a.y + (b.y - a.y) * share
  out.z = a.z + (b.z - a.z) * share
  out.heading = a.heading + (b.heading - a.heading) * share
  out.steep = a.steep + (b.steep - a.steep) * share
  return out
}

const between = (a: Along, b: Along, share: number) => mix(a, b, share, { ...a })

/** A way by some points, from each straight to the next. Their headings must not jump by a full turn. */
export class Track {
  readonly #points: readonly Along[]
  /** How far along each point is. */
  readonly at: number[] = [0]

  constructor(points: readonly Along[]) {
    this.#points = points
    for (const [i, b] of points.slice(1).entries()) {
      const a = points[i]!
      this.at.push(this.at[i]! + Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z))
    }
  }

  get length(): number {
    return this.at.at(-1)!
  }

  /** Fills in what it is like so far along. */
  locate<Place extends Along>(along: number, out: Place): Place {
    let i = 1
    while (i < this.at.length - 1 && this.at[i]! < along) i++
    const from = this.at[i - 1]!
    return mix(this.#points[i - 1]!, this.#points[i]!, (along - from) / (this.at[i]! - from), out)
  }
}

/** A chairlift and tow belt as they stand on the island. */
export interface Lift {
  /** The round of the seats, from where penguins sit down, and where on it they get off. */
  chairs: Track
  getsOff: number
  /** How far one chair is behind another. */
  chairGap: number
  tubes: Track
  tubeGap: number
  belt: Track
  barGap: number
  /** How far along its way a tube is where the belt starts. */
  beltStart: number
  wheels: (Point3 & { reach: number })[]
}

const lifts = new WeakMap<Thing, Lift>()

/** The lift of a Sled Mountain. */
export function liftOf(mountain: Thing): Lift {
  if (!lifts.has(mountain)) lifts.set(mountain, newLift(mountain))
  return lifts.get(mountain)!
}

function newLift(mountain: Thing): Lift {
  const toIsland = islandPoints(mountain, baseOf(mountain))
  const turn = (mountain.turn * Math.PI) / 180
  const seat = (x: number, y: number, up: number, heading: number): Along => {
    const at = toIsland([x, y, up])
    return { ...at, y: at.y - DROP, heading: heading + turn, steep: 0 }
  }
  /** Round a wheel from one angle to another, which goes counterclockwise as seen from above. */
  const round = ({ x, y, up, reach }: typeof FOOT, from: number, to: number) => {
    const [parts, out] = [Math.ceil((to - from) / 15), reach + OUT / mountain.size]
    return Array.from({ length: parts + 1 }, (_, k) => {
      const angle = ((from + ((to - from) * k) / parts) * Math.PI) / 180
      return seat(x + out * Math.cos(angle), y + out * Math.sin(angle), up, angle + Math.PI)
    })
  }
  /** The seat of a chair halfway along a cable. */
  const halfway = (a: Along, b: Along) => {
    const at = between(a, b, 0.5)
    return { ...at, y: at.y - SAG * mountain.size }
  }
  // The cables run beside the line from wheel to wheel.
  const side = (Math.atan2(FOOT.x - TOP.x, TOP.y - FOOT.y) * 180) / Math.PI
  const [start, rise] = [round(FOOT, SITS_DOWN, side), round(TOP, side, GETS_OFF)]
  const [over, end] = [round(TOP, GETS_OFF, side + 180), round(FOOT, side + 180, SITS_DOWN + 360)]
  const goingUp = [...start, halfway(start.at(-1)!, rise[0]!), ...rise]
  const chairs = new Track([...goingUp, ...over.slice(1), halfway(over.at(-1)!, end[0]!), ...end])

  const [foot, top] = [toIsland(BELT_FOOT), toIsland(BELT_TOP)]
  const [dx, dz] = [top.x - foot.x, top.z - foot.z]
  const level = (at: Point3): Along => ({ ...at, heading: Math.atan2(dx, dz), steep: 0 })
  const steep = Math.atan2(top.y - foot.y, Math.hypot(dx, dz))
  const [low, high] = [
    { ...level(foot), steep },
    { ...level(top), steep },
  ]
  const [heap, summit] = [level(toIsland(HEAP)), level(toIsland(SUMMIT_HEAP))]
  const belt = new Track([low, high])
  // About the ends of the belt, tubes tip over onto it and back to the level.
  const TIPS = 0.06
  const tubes = new Track([
    heap,
    between(heap, level(foot), 0.75),
    between(low, high, TIPS),
    between(low, high, 1 - TIPS),
    between(level(top), summit, 0.3),
    summit,
  ])
  const barGap = belt.length / BARS
  return {
    chairs,
    getsOff: chairs.at[goingUp.length - 1]!,
    chairGap: chairs.length / CHAIRS,
    tubes,
    tubeGap: barGap,
    belt,
    barGap,
    beltStart: tubes.at[2]! - TIPS * belt.length,
    wheels: [FOOT, TOP].map(({ x, y, up, reach }) =>
      Object.assign(toIsland([x, y, up]), { reach: reach * mountain.size }),
    ),
  }
}

/** Puts those who take the chairlift in its chairs, and sees them off at the top. */
export class LiftRides implements Together {
  /** How far the cable has gone when the chair is there that somebody waits for or sits in. */
  readonly #boards = new WeakMap<Rest, number>()
  readonly #seat: Along = { x: 0, y: 0, z: 0, heading: 0, steep: 0 }

  advance(_: number, walkers: readonly Walker[], clock: number) {
    const gone = clock * CABLE_SPEED
    for (const walker of walkers) {
      const { rest, outing } = walker
      const step = currentStep(walker)
      if (!rest || !step?.stay?.lift) continue
      const { chairs, chairGap, getsOff } = liftOf(step.stay.lift)
      if (!this.#boards.has(rest)) this.#boards.set(rest, Math.ceil((gone + HOP) / chairGap) * chairGap)
      const along = gone - this.#boards.get(rest)!
      if (along < -HOP) continue
      const seat = chairs.locate(Math.min(getsOff, Math.max(0, along)), this.#seat)
      if (along < 0) leap(walker, step, seat, step.stay.heading, seat.heading, 1 + along / HOP, HOP_ON)
      else if (along <= getsOff) {
        put(walker, seat, seat.heading)
        rest.pose = "sit"
      } else {
        const top = outing!.hangout.steps[outing!.step + 1]!
        const share = Math.min(1, (along - getsOff) / HOP)
        leap(walker, seat, top, seat.heading, seat.heading, share, HOP_OFF)
        if (share === 1) rest.seconds = 0
      }
    }
  }
}

/** Puts a penguin somewhere, facing some way. */
function put(walker: Walker, { x, y, z }: Point3, heading: number) {
  walker.fromX = walker.toX = x
  walker.fromY = walker.toY = y
  walker.fromZ = walker.toZ = z
  walker.heading = heading
}

/** Puts a penguin somewhere on a hop from one point to another, `high` over the straight line at most. */
function leap(walker: Walker, a: Point3, b: Point3, from: number, to: number, share: number, high: number) {
  const y = a.y + (b.y - a.y) * share + high * 4 * share * (1 - share)
  const turn = Math.atan2(Math.sin(to - from), Math.cos(to - from)) // the shorter way
  const gone = 1 - (1 - share) ** 3 // fast at first, to stay ahead of the chair until it is over or under its seat
  put(walker, { x: a.x + (b.x - a.x) * gone, y, z: a.z + (b.z - a.z) * gone }, from + turn * share)
  walker.rest!.pose = share < 1 ? "hop" : "stand"
}
