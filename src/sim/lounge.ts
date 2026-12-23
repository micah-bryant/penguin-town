import { currentStep, type Rest, type Walker } from "./cast"
import type { Point3 } from "./plan"
import { THROW } from "./pose"
import type { Activity } from "./rooms"

// What goes on in the Dance Lounge by the clock: red against blue at the targets, games at the arcade machines with a
// friend who cheers, and a wave to the dancers under the window in the floor.

/** The targets, the red one first, then that of blue and one that nobody throws at: where the middle of each is, as in
 * blender/rooms/danceLounge.py. */
export const TARGETS = [
  { x: 0, up: 0.97, z: -1.95 },
  { x: 0.62, up: 0.86, z: -1.95 },
  { x: -0.62, up: 0.86, z: -1.95 },
] as const
/** How much farther than its target and how much lower a snowball that misses hits the street behind that. */
const MISS = { farther: 0.19, lower: 0.5 }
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
      return [{ rest: walker.rest, spot, offset, side: Number(spot.x > 0) }]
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
    for (const { rest, spot, side } of players) {
      const k = Math.max(0, Math.floor((clock - match.first[side]!) / THROW.every))
      if (timeLeft(match, clock) < 0)
        rest.pose = scoreOf(match, side, clock).points > scoreOf(match, 1 - side, clock).points ? "rejoice" : "stoop"
      else rest.pose = k < THROWS ? "throw" : "stand"
      const { x, up, z } = TARGETS[side]!
      const { farther, lower } = match.hits[side]![k] ? { farther: 0, lower: 0 } : MISS
      rest.distance = Math.hypot(x * spot.scale - spot.x, z * spot.scale - spot.z) + farther * spot.scale
      rest.hitUp = (up - lower) * spot.scale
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
