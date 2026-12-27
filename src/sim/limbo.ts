import { currentStep, type Rest, type Walker } from "./cast"
import type { Point3 } from "./plan"
import { between, LIMBO, type Pose } from "./pose"
import type { Activity } from "./rooms"

// Limbo at the Surf Shop: one after the other goes under the bar and gets in line on the other side, and in the next round, in
// which the bar is lower, all come back. The last one of the lowest round knocks it down, and puts it up again.

/** The middle of the bar, and how high it is in each round, as in blender/rooms/surfShop.py, enlarged. They go along X. */
export const BAR = { x: -0.3875, z: 2.7125 }
export const HEIGHTS = [0.49, 0.43, 0.375, 0.325] as const
/** How far before the bar somebody starts, and how far behind it whoever has knocked it down stops to pick it up. */
const [START, STOPS] = [0.76, 0.3]
/** How late on the way between the bar and the line somebody turns toward the line, so that it does not walk through those in it. */
const CLEAR = 4
/** How long whoever has knocked it down takes to stop, and to get in line in the end, in seconds. */
const [STUMBLES, GOES] = [0.3, 0.9]
/** How high the bar jumps when it is hit, how long it falls, and how high it lies on the sand. */
const [BUMP, FALLS, LIES] = [0.12, 0.5, 0.015]
const ROUND = LIMBO.turns * LIMBO.lasts + LIMBO.pause
const GAME = ROUND * LIMBO.rounds
/** The first one is right under the bar when the room opens. */
const HEAD_START = 1.95

type Mark = Point3 & { activity: Activity }

const mix = (from: number, to: number, share: number) => from + (to - from) * share

/** The game with all who are in it. Its marks are on the left of the bar, where they come to and leave from. */
export class Limbo {
  /** Since when each has been in the line. Whoever comes while its place is on the other side waits until that is over. */
  readonly #joined = new WeakMap<Rest, number>()
  /** How high the bar is, and how far it has turned over. */
  readonly bar = { up: HEIGHTS[0] as number, roll: 0 }

  advance(clock: number, spots: ReadonlyMap<Walker, Mark>) {
    const time = clock + HEAD_START
    const inGame = time % GAME
    const round = Math.floor(inGame / ROUND)
    const inRound = inGame - round * ROUND
    /** Which way they go in this round, along X. */
    const way = round % 2 ? -1 : 1
    const line = [...spots].flatMap(([walker, mark]) => {
      if (mark.activity !== "limbo" || !walker.rest) return []
      // Who begins changes from game to game, so that not always the same one knocks the bar down.
      const k = (Math.round((BAR.x - mark.x) / 0.465) + Math.floor(time / GAME)) % LIMBO.turns
      return [{ walker, rest: walker.rest, mark, k, since: inRound - k * LIMBO.lasts }]
    })
    for (const { rest, k, since } of line) {
      const isOnTheLeft = way > 0 ? since < 0 : since > LIMBO.lifted + GOES
      if (this.#joined.has(rest) || !(isOnTheLeft || clock === 0)) continue
      this.#joined.set(rest, clock)
      // It leaves late in a pause, when all are back in line, once it has been to the other side and back.
      const ends = Math.ceil((inGame + ROUND) / (2 * ROUND)) * 2 * ROUND
      rest.seconds = rest.time + ends - inGame - LIMBO.pause + 1.1 + k * 0.25
    }
    const able = line.filter(({ rest, since }) => (this.#joined.get(rest) ?? Infinity) <= Math.max(0, clock - since))
    const last = round === LIMBO.rounds - 1 ? able.toSorted((a, b) => b.k - a.k)[0] : undefined
    /** Somebody has just come through, or knocked it down. */
    const isClapping = line.some(
      ({ rest, since }) => this.#joined.has(rest) && since > LIMBO.hits && since < LIMBO.lasts,
    )
    for (const each of line) {
      const { walker, rest, mark, since } = each
      const far = BAR.x - mark.x
      const now = this.#joined.has(rest) ? onTheWay(since, way, far, each === last) : undefined
      const side = !this.#joined.has(rest) ? -1 : since < 0 ? -way : way
      const x = BAR.x + (now ? now.along * way : side * far)
      const z = mix(mark.z, BAR.z, now?.out ?? 0)
      const isWalking = now?.pose === "walk"
      const [aheadX, aheadZ] = isWalking
        ? [x - walker.toX, z - walker.toZ]
        : [now?.looks ?? BAR.x - x, now ? 0 : BAR.z - z]
      if (aheadX !== 0 || aheadZ !== 0) walker.heading = Math.atan2(aheadX, aheadZ)
      Object.assign(walker, { fromX: x, toX: x, fromZ: z, toZ: z })
      rest.pose = now?.pose ?? (isClapping ? "applaud" : "stand")
      currentStep(walker)!.stay!.offset = now?.pose === "limbo" ? clock - inGame : undefined
    }
    this.#moveBar(round, inRound, last?.since ?? -1)
  }

  #moveBar(round: number, inRound: number, since: number) {
    const [high, next] = [HEIGHTS[round]!, HEIGHTS[(round + 1) % LIMBO.rounds]!]
    const { hits, lifts, lifted, pause } = LIMBO
    if (since < hits) {
      this.bar.up = mix(high, next, between(inRound, ROUND - pause + 0.4, ROUND - 0.4))
      this.bar.roll = 0
      return
    }
    const fallen = Math.min(1, (since - hits) / FALLS)
    const down = mix(high, LIES, fallen ** 2) + Math.sin(fallen * Math.PI) * BUMP
    this.bar.up = mix(down, HEIGHTS[0], between(since, lifts, lifted))
    this.bar.roll = fallen * Math.PI
  }
}

/** Where somebody is so long after its turn began, what it does there, and which way along X it looks. Nothing while it is in line. */
function onTheWay(since: number, way: number, far: number, isClumsy: boolean) {
  const { starts, through, back, hits, bends, lifts, lifted } = LIMBO
  /** How far along the way it is, and how far from the line toward the bar. */
  const at = (pose: Pose, along: number, out = 1, looks = way) => ({ pose, along, out, looks })
  const ends = isClumsy ? lifted + GOES : back
  if (since < 0 || since >= ends) return undefined
  if (since < starts) return at("walk", mix(-far, -START, since / starts), 1 - (1 - since / starts) ** CLEAR)
  const under = mix(-START, START, (since - starts) / (through - starts))
  if (since < (isClumsy ? hits : through)) return at("limbo", under)
  const [from, goes] = isClumsy ? [STOPS, lifted] : [START, through]
  if (since >= goes) {
    const share = (since - goes) / (ends - goes)
    return at("walk", mix(from, far, share), 1 - share ** CLEAR)
  }
  const hit = mix(-START, START, (hits - starts) / (through - starts))
  const stopped = Math.min(1, (since - hits) / STUMBLES)
  const pose = since < bends ? "stand" : since < lifts ? "stoop" : "lift"
  return at(pose, mix(hit, STOPS, stopped), 1, stopped < 1 ? way : -way)
}
