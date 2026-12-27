import { currentStep, type Rest, type Walker } from "./cast"
import type { Point3 } from "./plan"
import { THROW } from "./pose"
import type { Activity } from "./rooms"

// What goes on in the Dance Lounge by the clock: red against blue at the targets, games at the arcade machines with a
// friend who cheers, and a wave to the dancers under the window in the floor.

/** Where the middle of a target is once it has risen between the houses, and where a snowball that misses it hits a roof, in tiles,
 * as in blender/rooms/danceLounge.py. */
export const TARGETS = [
  { x: -0.72, up: 0.7, z: -2.85, miss: { x: -0.64, up: 0.62, z: -2.6 } },
  { x: -0.93, up: 0.51, z: -2.5, miss: { x: -0.45, up: 0.43, z: -2.5 } },
  { x: -0.27, up: 0.61, z: -3.15, miss: { x: -0.32, up: 0.44, z: -2.88 } },
  { x: 0.25, up: 0.61, z: -3.15, miss: { x: 0.36, up: 0.44, z: -2.88 } },
  { x: 0.66, up: 0.7, z: -2.85, miss: { x: 0.7, up: 0.62, z: -2.59 } },
  { x: 0.83, up: 0.51, z: -2.5, miss: { x: 0.44, up: 0.43, z: -2.5 } },
] as const
/** In which order red's rise. Blue's do in the same, but three later, so that no two are ever at the same place. */
const ORDER = [2, 5, 0, 3, 1, 4] as const
/** Seconds from the beginning of a throw until its target rises and sinks, and how long that takes. */
const SHOWS = { from: -1.5, to: 2.4, takes: 0.4 }
/** How long a target that is hit takes to tip over, in seconds. */
const TIPS = 0.15
/** While nobody plays, each place has one for some seconds of so many. */
const IDLE = { every: 15, shows: 4.5 }
/** When somebody turns to its next target, in seconds since it began to throw at the last one. */
const TURNS = { from: 2, to: 2.7 }
/** How high a snowball flies there for how far it goes, so that it stays under the top of the frame. */
const LOB_LOW = 0.35
/**
 * How many times each of the two throws, and how often it hits. All of it has to fit into the time that MEETINGS gives to
 * `throw`.
 */
const [THROWS, HITS] = [7, 0.7]
/** How long after the last throw it is over, in seconds. */
const AFTER = 0.5
/** For how long, at the end of a game at a machine, one sees whether it is won, in seconds. */
const RESULT = 2.8
/** Whoever cheers jumps for the first of so many seconds, and then talks away. */
const CHEERS = { every: 5, jumps: 2 }
/**
 * When somebody at the window waves, and how often: for as long as the pose does, which starts anew every 4 seconds.
 */
const WAVES = { every: 8, from: 4, to: 5.5 }

/** A match at the targets, red's half of it first. */
export interface Match {
  /** When each picks up its first snowball, by the clock of the room. */
  first: readonly [number, number]
  /** Which of its throws hit. */
  hits: readonly [boolean[], boolean[]]
}

/** Seconds until a match is over, or less than 0 since then. */
export const timeLeft = ({ first }: Match, clock: number) =>
  Math.max(...first) + (THROWS - 1) * THROW.every + THROW.lands + AFTER - clock

/** How many hits a side has by now, and for how long the last one has been, in seconds. */
export function scoreOf({ first, hits }: Match, side: number, clock: number) {
  const since = clock - first[side]! - THROW.lands
  const landed = hits[side]!.flatMap((isHit, k) => (isHit && since >= k * THROW.every ? [since - k * THROW.every] : []))
  return { points: landed.length, ago: landed.at(-1) }
}

/** Which target a side throws at with its k-th snowball. */
export const aimOf = (side: number, k: number) => ORDER[(k + side * 3) % ORDER.length]!

/** From 0 to 1 while t goes from one to another. */
const ramp = (t: number, from: number, to: number) => Math.min(1, Math.max(0, (t - from) / (to - from)))
/** From 0 up to 1 and down again. */
const shown = (t: number, from: number, to: number) => ramp(t, from, from + SHOWS.takes) - ramp(t, to, to + SHOWS.takes)

/** What one sees at each place: whether it is a target of red (0) or of blue (1), how far it has risen, and how far it has tipped. */
export function targetsAt(clock: number, match?: Match) {
  const start = match ? Math.min(...match.first) : 0
  const isFree = match ? 1 - ramp(clock, start, start + SHOWS.takes) + ramp(-timeLeft(match, clock), 1, 1.5) : 1
  const places = TARGETS.map((_, i) => {
    const t = (clock + (ORDER.indexOf(i as 0) * IDLE.every) / ORDER.length) % IDLE.every
    return { side: i % 2, raised: shown(t, 0, IDLE.shows) * isFree, tipped: 0 }
  })
  for (const side of match ? [0, 1] : [])
    for (let k = 0; k < THROWS; k++) {
      const begins = match!.first[side]! + k * THROW.every
      const t = clock - begins
      const raised = shown(t, Math.max(SHOWS.from, start - begins), SHOWS.to) // the first ones only once both are there
      const i = aimOf(side, k)
      if (raised <= places[i]!.raised) continue
      places[i] = { side, raised, tipped: match!.hits[side]![k] ? ramp(t, THROW.lands, THROW.lands + TIPS) : 0 }
    }
  return places
}

/** Which throws hit: not all of them, and one of the two hits more often. */
function drawHits(): [boolean[], boolean[]] {
  const miss = Math.floor(Math.random() * (THROWS - 1))
  const draw = () => Array.from({ length: THROWS }, (_, k) => k !== miss && Math.random() < HITS)
  const [red, blue] = [draw(), draw()]
  if (red.filter(Boolean).length === blue.filter(Boolean).length) red[THROWS - 1] = !red[THROWS - 1]
  return [red, blue]
}

type Spots = ReadonlyMap<Walker, Point3 & { activity: Activity; scale: number }>

export class Lounge {
  /** The last match at the targets. */
  match: Match | undefined
  /** Whether a game at a machine that is over is won, by the stay of whoever played it or cheered. */
  readonly #won = new WeakMap<Rest, boolean | undefined>()

  advance(clock: number, spots: Spots) {
    this.#compete(clock, spots)
    this.#play(spots)
    for (const [{ rest }, { activity }] of spots) {
      if (activity !== "lookDown" || !rest) continue
      const t = rest.time % WAVES.every
      rest.pose = t > WAVES.from && t < WAVES.to ? "wave" : "stoop"
    }
  }

  /** Two at the targets throw in turns until each has done so THROWS times, and then one sees who has won. */
  #compete(clock: number, spots: Spots) {
    const players = [...spots].flatMap(([walker, spot]) => {
      const { offset } = currentStep(walker)?.stay ?? {}
      // Before it is known by how much one is ahead, whoever is there waits.
      if (spot.activity !== "throw" || !walker.rest || offset === undefined) return []
      return [{ walker, rest: walker.rest, spot, offset, side: Number(spot.x > 0) }]
    })
    const start = Math.max(...players.map(({ offset }) => offset))
    if (players.length === 2 && start !== (this.match && Math.min(...this.match.first))) {
      // Whoever is ahead has nearly done with a throw by then, which doesn't count.
      const first = [start, start]
      for (const { offset, side } of players) if (offset < start) first[side] = offset + THROW.every
      this.match = { first: first as [number, number], hits: drawHits() }
    }
    const { match } = this
    if (!match) return
    for (const { walker, rest, spot, side } of players) {
      const k = Math.max(0, Math.floor((clock - match.first[side]!) / THROW.every))
      if (timeLeft(match, clock) < 0)
        rest.pose = scoreOf(match, side, clock).points > scoreOf(match, 1 - side, clock).points ? "rejoice" : "stoop"
      else rest.pose = k < THROWS ? "throw" : "stand"
      const at = (n: number) => {
        const target = TARGETS[aimOf(side, n)]!
        const { x, up, z } = match.hits[side]![n] ? target : target.miss
        const [dx, dz] = [x * spot.scale - spot.x, z * spot.scale - spot.z]
        return { distance: Math.hypot(dx, dz), hitUp: up * spot.scale, heading: Math.atan2(-dx, -dz) + Math.PI }
      }
      const last = Math.min(k, THROWS - 1)
      const [aim, next] = [at(last), at(Math.min(last + 1, THROWS - 1))]
      const t = clock - match.first[side]! - last * THROW.every
      Object.assign(rest, { distance: aim.distance, hitUp: aim.hitUp, lob: LOB_LOW })
      walker.heading = aim.heading + (next.heading - aim.heading) * ramp(t, TURNS.from, TURNS.to)
    }
  }

  /**
   * Whoever cheers at a machine does so until the game is over. Then the player is glad and its friend with it, or it
   * lets its head hang and is talked to.
   */
  #play(spots: Spots) {
    for (const [player, { activity }] of spots) {
      if (activity !== "arcade" || !player.rest) continue
      const key = currentStep(player)!.stay!.company?.[0]
      const friend = [...spots.keys()].find(({ outing }) => outing!.hangout.key === key)
      const both = [player.rest, friend?.rest].filter((rest) => rest !== undefined)
      const isOver = both.some(({ seconds, time }) => seconds - time < RESULT)
      const isWon = isOver ? (this.#won.get(player.rest) ?? Math.random() < 0.5) : undefined
      for (const rest of both) this.#won.set(rest, isWon)
    }
    for (const [{ rest }, { activity }] of spots) {
      if (!rest || (activity !== "arcade" && activity !== "cheerOn")) continue
      const isWon = this.#won.get(rest)
      if (isWon || (rest.pose === "talk" && isWon === undefined && rest.time % CHEERS.every < CHEERS.jumps))
        rest.pose = "rejoice"
      else if (isWon === false && activity === "arcade") rest.pose = "stoop"
    }
  }
}
