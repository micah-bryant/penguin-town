import type { ThingType } from "./catalog"
import type { Side } from "./hockey"
import type { Play, PlaySpot, Thing } from "./layout"
import type { Pace } from "./pace"
import type { PetHome, PetStop } from "./pets"
import type { Pose } from "./pose"

// How what penguins do, out on the island and in rooms, is written down, and the small steps it is put together from.

/**
 * What a penguin has with it: a tube to slide on, a board under its feet, or something in its flippers. It carries a
 * skateboard while it walks, and puts it down in front of it to sit.
 */
export type Gear =
  | "tube"
  | "skateboard"
  | "surfboard"
  | "pizza"
  | "trolley"
  | "luggage"
  | "mug"
  | "tray"
  | "coffee"
  | "emptyTray"
  | "cups"
  | "peel"
  | "parcels"
  | "balloon"
  | "ball"
  | "brush"
  | "jackhammer"
  | "guitar"
  | "tuba"
  | "maracas"
  | "drumsticks"
  | "catch"
  | "note"
  | "papers"
  | "newspaper"
  | "page"
  | "jetpack"
  | "amber"

/** A place on the island, in tiles, or in a room, in its own units, with the height. */
export interface Point3 {
  x: number
  y: number
  z: number
}

/** Where a penguin goes next at a place, and what it does once there. */
export interface Step extends Point3 {
  /** How it moves there, when not walking, and how many tiles a second. */
  gait?: Pose | undefined
  speed?: number | undefined
  gear?: Gear | undefined
  /** The way the surface faces there, one tile long; left out when straight up. Riders stand square to it. */
  normal?: Direction | undefined
  /** Whether it faces where it comes from, as down a ladder. */
  isBackward?: true | undefined
  /** Whether its pet rides there in its lap, instead of trotting along behind. Until it sits down, its pet waits. */
  lap?: true | undefined
  /** How large the snowball is that it has rolled there, from side to side. It grows on the way. */
  ball?: number | undefined
  /** How much of what it leaves behind there is from then on: see Trace. */
  mark?: number | undefined
  /** Whoever goes there waits until nobody else is there or on the way. */
  alone?: true | undefined
  stay?: Stay | undefined
}

export type Direction = Point3

export interface Stay {
  pose: Pose
  seconds: number
  heading: number
  /** How far away what it throws a snowball at is. */
  aim?: number | undefined
  /** How high above the thrower's feet the snowball hits. */
  aimUp?: number | undefined
  /** Where its pet goes meanwhile. */
  pet?: PetStop[] | undefined
  /** It is out of sight, inside something. */
  hidden?: true | undefined
  /** For what several do in time with each other: how many seconds behind the clock of them all it is with its pose. */
  offset?: number | undefined
  /** What it is that the other one of a pair does, by the key of that. */
  partner?: string | undefined
  /** What others do together with it, by the keys of that: see MEETINGS. */
  company?: readonly string[] | undefined
  /** What it is on the guided tour, for which it waits there: see Tour. */
  tour?: "guide" | "guest" | undefined
  /** Where on the table before it its food is, seen from the penguin. */
  table?: { ahead: number; up: number } | undefined
  /** What it thinks of when it starts: see thoughts.ts. */
  bubble?: string | undefined
  /** The color of what it eats, reads, digs up, shakes off, plays with or has caught. */
  color?: number | undefined
  /** Its discs in the board of four in a row before it: see fourInARow.ts. */
  discs?: Disc[] | undefined
  /** How many coffees a barista has on the counter, the one being made included. */
  cups?: number | undefined
  /** How many pizzas a cook has on the counter, the one being made included. */
  pizzas?: number | undefined
  /** Where what it carries comes from, or where it puts that down. */
  takes?: Point3 | undefined
  puts?: Point3 | undefined
  /** Which part of the Dock's boat it is in, which takes it along: see Walkers.sailing. */
  aboard?: "wheel" | "stern" | "tube" | undefined
  /** The mountain up whose chairlift it rides from there to the next step, in the next chair: see LiftRides. */
  lift?: Thing | undefined
  /** Which goal it shoots at in the hockey match, which moves it about on the ice meanwhile: see Match. */
  shoots?: Side | undefined
}

/** A disc in a board of four in a row: its column, the one nearest to whoever dropped it being 0, how many rows up it is, and how far
 * it has got from the flipper to the board, 0 to 1. */
export interface Disc {
  column: number
  up: number
  reached: number
}

/** What a penguin leaves in the snow for a while: an angel, or a snowman, as far as it is made. */
export interface Trace {
  kind: "angel" | "snowman"
  place: Point3 & { heading: number }
  /** Nothing at 0, then ball by ball for a snowman, which has its face at 4. */
  stage: number
  /** Seconds since the penguin went. */
  age: number
}

/**
 * How many penguins are to be somewhere. When there are fewer than `least`, more come as soon as they can walk there; there
 * are never more than `most`. These are plain numbers, tuned by eye.
 */
export type Headcount = readonly [least: number, most: number]

/** A waiter's apron, the one of the Coffee Shop, a bellhop's cap and buttons, the costume of the snowman in the play, an outfit of the fashion show, something from the Sport Shop, or what the crew of the Pirate Ship has on. */
export type Costume =
  | "apron"
  | "coffeeApron"
  | "bellhop"
  | "snowman"
  | "dandy"
  | "party"
  | "diva"
  | "royal"
  | "movie"
  | "hockeyShirt"
  | "scarf"
  | "cheerDress"
  | "raceVest"
  | "miner"
  | "digger"
  | "tricorn"
  | "bandana"

/** One thing for a penguin to do. Outdoors only one does it at a time; in a room, each penguin has its own. */
export interface Hangout {
  /** No two that penguins are at meanwhile are the same, but for breaks outside a room. */
  key: string
  /** The place it is at, and how many penguins are to be there. Left out where that doesn't matter. */
  place?: { name: string; headcount: Headcount } | undefined
  /** Outdoors, the tile it is entered from, or none for a place that can't be walked to, which penguins never leave. */
  door?: { x: number; z: number } | undefined
  /**
   * Outdoors, from the door back to it, ending on it. Without a door, they go round and round. In a room, from where the
   * penguin is to where it does this.
   */
  steps: Step[]
  /** Whether a penguin walking its pet may come too. */
  pets: boolean
  /** The pet that lives there, to do it with for a penguin that brings none of its own. */
  pet?: Resident | undefined
  /** What is left behind there, and where. */
  trace?: Pick<Trace, "kind" | "place"> | undefined
  /** How penguins get there, if not at a walk. */
  pace?: Pace | undefined
  /** What whoever does this has on all the time. */
  wears?: Costume | undefined
}

export interface Resident {
  /** Which pet it is. */
  key: string
  home: PetHome
  /** The steps at which it joins the penguin and leaves it again, both in the same spot. */
  meet: number
  part: number
}

// Plans are written as in each place's Blender script, blender/models/<name>.py: x to the right, y toward the
// back, and the height. So a point can be checked against the model. Where a place stands larger than its model, so does
// its plan; speeds are the penguins' own, in tiles a second.
export type Point = readonly [x: number, y: number, up?: number]
export type Plan = Omit<Step, "x" | "y" | "z" | "normal" | "stay"> & {
  at: Point
  normal?: Point
  stay?: Omit<Stay, "heading" | "pet" | "partner" | "company" | "lift"> & {
    look: Point
    pet?: PetPlan[] | undefined
    /** The number of the other one's visit. */
    partner?: number
    company?: readonly number[]
    lift?: true
  }
}
/** A point on a pet's way, and how fast it slides there if it doesn't hop. */
export type PetPlan = readonly [at: Point, slide?: number]

export interface Visit {
  /** How to get there from the middle of the place, and back again unless `back` says otherwise. */
  way?: Plan[]
  doing: Plan[]
  back?: Plan[]
  /** The pet that waits by it to join in: where it lives, facing a point, and where it meets the penguin if not at `hub`. */
  pet?: { home: Point; look: Point; meet?: Point }
  trace?: { kind: Trace["kind"]; at: Point; look: Point }
}

export interface PlacePlan {
  /** How penguins get there, if not at a walk. */
  pace?: Pace
  /** How many penguins it is to have, where there is much to do. Any other place is empty at times, and full at others. */
  headcount?: Headcount
  /**
   * The ways in to `hub`, best first, each by some points. At a building or place, each starts from a door: a point just
   * outside, from which penguins step onto its ground, as high as that is there. None for a place that can't be walked
   * to: they are already there.
   */
  ways: { door?: Point; via: Point[] }[]
  /** An open spot in the middle that every visit starts from. */
  hub: Point
  /** How penguins get from its edge to `hub` and back, when not walking. */
  ride?: Omit<Plan, "at">
  visits: Visit[]
}

/** What there is to do at each type of thing. */
export type Plans = Partial<Record<ThingType | Play, PlacePlan>>

/** How large something stands on the island beside its plan; a spot on the bare snow has no size. */
export const sizeOf = (thing: Thing | PlaySpot) => ("size" in thing ? thing.size : 1)

/** Turns points of a place's plan into points on the island, given where it stands, how it is turned and how large it is. */
export function islandPoints(thing: Thing | PlaySpot, base = 0) {
  const { x, z, turn } = thing
  const size = sizeOf(thing)
  const angle = (turn * Math.PI) / 180
  const [cos, sin] = [Math.cos(angle), Math.sin(angle)]
  return ([across, back, high = 0]: Point) => {
    const [right, front, up] = [across * size, -back * size, high * size]
    return { x: x + right * cos + front * sin, y: base + up, z: z - right * sin + front * cos }
  }
}

export const walk = (...at: Point): Plan => ({ at })

/** Stays to do something, facing a point. A snowball is thrown at that point. */
export function stayAt(at: Point, pose: Pose, seconds: number, look: Point): Plan {
  const aim = pose === "throw" ? Math.hypot(look[0] - at[0], look[1] - at[1]) : undefined
  const aimUp = pose === "throw" && look[2] !== undefined ? look[2] - (at[2] ?? 0) : undefined
  return { at, stay: { pose, seconds, look, aim, aimUp } }
}

/**
 * Plays with its pet. A penguin turns to face its pet for that, and `pet` is where that is: behind it, where it trotted
 * after it, or the last point of the pet's own `route`.
 */
export const playAt = (at: Point, seconds: number, pet: Point, route?: PetPlan[]): Plan =>
  withPet(stayAt(at, "pet", seconds, pet), route)

/** Does it with those who are there on the visits of these numbers. */
export const withCompany = (plan: Plan, ...company: number[]): Plan => ({ ...plan, stay: { ...plan.stay!, company } })

/** Sits in the boat, or on the tube behind it. */
export const aboard = (plan: Plan, part: Stay["aboard"]): Plan => ({ ...plan, stay: { ...plan.stay!, aboard: part } })

/** Takes the pet along in the penguin's lap. */
export const inItsLap = (plan: Plan): Plan => ({ ...plan, lap: true })

/** Sends the pet somewhere while the penguin stays. */
export const withPet = (plan: Plan, pet?: PetPlan[]): Plan => ({ ...plan, stay: { ...plan.stay!, pet } })

/** Moves along points in a way other than walking. */
export const glide = (points: Point[], gait: Pose, speed: number, gear?: Gear): Plan[] =>
  points.map((at) => ({ at, gait, speed, gear }))

/** Rolls a snowball along points, from nothing to so far across. */
export const rolling = (points: Point[], across: number): Plan[] =>
  points.map((at, k) => ({ at, gait: "push", speed: 0.75, ball: 0.08 + ((across - 0.08) * (k + 1)) / points.length }))

/** A point on a surface, and which way the surface faces there. */
export interface Spot {
  at: Point
  normal: Point
}

/** The way from one point to another. */
export const towards = ([x, y, up]: Vector, [toX, toY, toUp]: Vector): Vector => [toX - x, toY - y, toUp - up]

export type Vector = readonly [x: number, y: number, up: number]

/** The points of a leap from one point to another, `high` over the straight line between them in its middle. */
export function arc(from: Point, to: Point, high: number, count = 5): Point[] {
  return Array.from({ length: count }, (_, k) => {
    const share = (k + 1) / count
    const between = (axis: 0 | 1 | 2) => (from[axis] ?? 0) + ((to[axis] ?? 0) - (from[axis] ?? 0)) * share
    return [between(0), between(1), between(2) + high * 4 * share * (1 - share)]
  })
}

/** A hop up onto something, or down from it. */
export const hopTo = (from: Point, to: Point, high = 0.18): Plan[] => glide(arc(from, to, high), "hop", 1.8)

/** About how long a penguin lying on its belly is. */
const LONG = 0.4

/**
 * Along points on its belly, square to the way its body lies: from its feet to where its head is, further along. The
 * speeds are for each leg in turn, and the last one for all that are left.
 */
export function onItsBelly(from: Point, points: Point[], gait: "belly" | "swim", speeds: number[]): Plan[] {
  const all = [from, ...points]
  return points.map((at, i) => {
    let [k, left] = [i + 1, LONG]
    let [head, last]: [Point, Point] = [at, at]
    while (left > 0 && k + 1 < all.length) {
      const next = all[++k]!
      const far = Math.hypot(next[0] - last[0], next[1] - last[1], (next[2] ?? 0) - (last[2] ?? 0))
      const share = Math.min(1, left / (far || 1))
      const mix = (axis: 0 | 1 | 2) => (last[axis] ?? 0) + ((next[axis] ?? 0) - (last[axis] ?? 0)) * share
      head = [mix(0), mix(1), mix(2)]
      last = next
      left -= far
    }
    const [x, y, up] = towards([at[0], at[1], at[2] ?? 0], [head[0], head[1], head[2] ?? 0])
    const flat = Math.hypot(x, y)
    const length = Math.hypot(flat, up)
    const normal: Point =
      flat > 1e-6 ? [(-x / flat) * (up / length), (-y / flat) * (up / length), flat / length] : [0, 0, 1]
    return { at, normal, gait, speed: speeds[Math.min(i, speeds.length - 1)]! }
  })
}
