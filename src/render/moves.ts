import type { Pose } from "../sim/pose"
import { between } from "../sim/pose"
import type { Place } from "./penguins"
import { during, POSES, STANDING, type Stance } from "./poses"

/**
 * How everybody moves, whatever it does: a pose says where its limbs should be, and this how they get there. Plain numbers,
 * tuned by eye: seconds, tiles and radians, unless it says something else.
 */
const MOVES = {
  /**
   * What the limbs hang on. `pace` is how quickly each gets to where it should be. With a `damping` of 1 it stops there, and
   * with less it goes past and comes back. Whatever moves smoothly is followed to the moment, so that flippers meet what they
   * hold. But a limb can't start or stop faster than its `strength` allows, in tiles or radians per second and second, and
   * what should go faster than `fastest` has jumped, as from one pose to another: the limb sets out for that anew, and with a
   * `windUp` first goes the other way a little.
   */
  springs: {
    facing: { pace: 11, damping: 0.72, strength: 50, fastest: 12, windUp: 0 },
    body: { pace: 15, damping: 0.55, strength: 50, fastest: 12, windUp: 0.3 },
    height: { pace: 24, damping: 0.6, strength: 40, fastest: 1.5, windUp: 0.3 },
    flippers: { pace: 18, damping: 0.5, strength: 60, fastest: 14, windUp: 0.45 },
    feet: { pace: 34, damping: 0.8, strength: 300, fastest: 14, windUp: 0 },
    head: { pace: 13, damping: 0.75, strength: 50, fastest: 12, windUp: 0 },
  },
  /** By how much the flippers are behind when the body leans, bows and rises, and how far they fly out when it spins. */
  behind: { lean: 0.05, bow: 0.05, lift: 0.16, spin: 0.03 },
  /** Setting out and stopping: how far the body bows and the flippers swing for each tile a second it gets faster or slower. */
  weight: { bow: 0.13, flippers: 0.3, starts: 14, settles: 4.5 },
  /** Going round a corner: how far it leans into that, at most too. */
  corner: { lean: 0.022, most: 0.16 },
  /** Running is a quicker walk: from how fast on, all out at how fast, how much longer its steps are, and how far it bows. */
  run: { from: 1.3, all: 1.7, longer: 0.35, bow: 0.08 },
  /** Turning on the spot, it steps from foot to foot: from how fast on, how many steps, and how high. */
  shuffle: { from: 0.9, steps: 4.6, toes: 0.45, lean: 0.045 },
  /** Sitting down and getting up again: how hard it bows forward and pushes itself up. */
  seat: { bow: 2.6, lift: 0.5 },
  /** What nobody thinks about, for whoever is at ease: how often, how far, and for how long. */
  breath: { every: 3.4, stretch: 0.016, flippers: 0.025 },
  shift: { every: 9, lean: 0.032 },
  glance: { every: 5.5, chance: 0.6, look: 0.6, nod: 0.1, lasts: 1.2 },
  flick: { every: 13, chance: 0.5, out: 0.4, lasts: 0.5 },
  blink: { every: 4.1, lasts: 0.17 },
  /** How differently everybody does that: how much faster or slower, and larger or smaller. */
  own: { pace: 0.18, size: 0.3 },
  /**
   * How the head goes along: how level it stays when the body leans and bows, how far it follows the flippers down and to the
   * side, and how much of the way it turns to whom it has company from.
   */
  head: { level: 0.55, bow: 0.3, down: 0.14, side: 0.16, other: 0.7 },
}

/** Which limb hangs on which spring. The body comes first, as the flippers follow it. */
const SPRING_OF: Record<keyof Stance, keyof typeof MOVES.springs> = {
  turn: "facing",
  bow: "body",
  lean: "body",
  lift: "height",
  stretch: "height",
  hop: "height",
  leftOut: "flippers",
  leftForward: "flippers",
  rightOut: "flippers",
  rightForward: "flippers",
  leftStep: "feet",
  leftToes: "feet",
  rightStep: "feet",
  rightToes: "feet",
  look: "head",
  nod: "head",
  cock: "head",
  lids: "head",
}
const NAMES = Object.keys(SPRING_OF) as (keyof Stance)[]
const COUNT = NAMES.length
const [TURN, BOW, LEAN, LIFT] = [0, 1, 2, 3] as const
const FLIPPERS = NAMES.indexOf("leftOut")
const TOES = NAMES.indexOf("leftToes")
const FULL_TURN = Math.PI * 2

/** How much at ease somebody is who does this, 0 to 1. Whoever isn't here is busy. */
const AT_EASE: Partial<Record<Pose, number>> = {
  stand: 1,
  sit: 1,
  hold: 0.5,
  walk: 0.5,
  carry: 0.3,
  bring: 0.4,
  keep: 0.6,
  cart: 0.3,
  chat: 0.35,
  drink: 0.5,
  eat: 0.4,
  munch: 0.4,
  toast: 0.6,
  recline: 0.4,
  fish: 0.4,
  show: 0.4,
  cheer: 0.5,
}
const WALKS = new Set<Pose>(["walk", "carry", "bring", "lead", "cart"])
/** What has to be right to the moment, as something is hit or thrown: limbs are as strong and fast there as they have to be. */
const EXACT = new Set<Pose>(["throw", "swing", "volley", "hoops", "clap", "applaud"])
/** What somebody does whose way is blocked for a moment. */
const HALTS: Partial<Record<Pose, Pose>> = { walk: "stand", carry: "hold", bring: "keep" }
/** Whoever is slower than this, in tiles a second, doesn't walk, and whoever is faster than that was put somewhere else. */
const [HALT, LEAP] = [0.12, 5]

/** How a spring moves on in a frame, worked out exactly, so that long frames can't shake it. */
interface Swing {
  stays: number
  drifts: number
  pulls: number
  slows: number
  /** The most its goal can speed up in this frame, and move, or it counts as a jump. */
  most: number
  fastest: number
  windUp: number
}

/** Fills in how the spring of a limb moves on in so many seconds. */
function setSwing(swing: Swing, name: keyof Stance, seconds: number) {
  const { pace, damping, strength, fastest, windUp } = MOVES.springs[SPRING_OF[name]]
  const swings = pace * Math.sqrt(Math.max(1e-6, 1 - damping * damping)) // which is divided by
  const left = Math.exp(-damping * pace * seconds)
  const [cos, sin] = [Math.cos(swings * seconds) * left, (Math.sin(swings * seconds) * left) / swings]
  swing.stays = cos + damping * pace * sin
  swing.drifts = sin
  swing.pulls = -pace * pace * sin
  swing.slows = cos - damping * pace * sin
  swing.most = strength * seconds
  swing.fastest = fastest * seconds
  swing.windUp = windUp * pace
}

const within = (value: number, most: number) => Math.min(most, Math.max(-most, value))

/** A number from 0 to 1 that depends only on who it is and on which time this is. */
function own(i: number, k: number) {
  const n = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453
  return n - Math.floor(n)
}

/** One penguin as it moves. */
interface Mover {
  /** Undefined for one that has just come into view. */
  pose: Pose | undefined
  /** Where each limb should have been and how fast that went, in the order of NAMES. */
  readonly goal: Float64Array
  readonly goes: Float64Array
  /** How far each limb is from there, and how fast that changes. */
  readonly off: Float64Array
  readonly drift: Float64Array
  x: number
  z: number
  /** How fast it walks, and has walked for a while. */
  walks: number
  walked: number
  /** By how many tiles its feet are behind, as its steps are longer when it runs. */
  saved: number
  /** How far it has turned in all. */
  turned: number
  /** For how long it has been seen, and how much at ease it is, 0 to 1. */
  seen: number
  ease: number
  /** What sets its small movements apart from others'. */
  readonly pace: number
  readonly size: number
  readonly phase: number
}

const newMover = (i: number): Mover => ({
  pose: undefined,
  goal: new Float64Array(COUNT),
  goes: new Float64Array(COUNT),
  off: new Float64Array(COUNT),
  drift: new Float64Array(COUNT),
  x: 0,
  z: 0,
  walks: 1,
  walked: 1,
  saved: 0,
  turned: 0,
  seen: 0,
  ease: 0,
  pace: 1 + (own(i, 1) * 2 - 1) * MOVES.own.pace,
  size: 1 + (own(i, 2) * 2 - 1) * MOVES.own.size,
  phase: own(i, 3) * 60,
})

/** Moves the limbs of many penguins. */
export class Movers {
  /** How the one moved last holds itself, with `turn` as the way it faces. It is filled in again for each one. */
  readonly now: Stance = { ...STANDING }
  readonly #goal: Stance = { ...STANDING }
  #all: Mover[] = []
  /** The springs of all limbs for frames of this many seconds. */
  readonly #swings: Swing[] = NAMES.map(() => ({
    stays: 1,
    drifts: 0,
    pulls: 0,
    slows: 1,
    most: 0,
    fastest: 0,
    windUp: 0,
  }))
  #seconds = -1

  /** Forgets how everyone was standing. */
  forget() {
    this.#all = []
  }

  /** One that nobody sees starts afresh when it comes back into view. */
  lose(i: number) {
    if (this.#all[i]) this.#all[i].pose = undefined
  }

  /**
   * Moves one by `seconds`, which has been in a pose for `time`, and fills in `now`. For those `far` away what is small is
   * left out.
   */
  move(i: number, place: Place, wanted: Pose, time: number, seconds: number, far: boolean) {
    const [goal, now] = [this.#goal, this.now]
    const mover = (this.#all[i] ??= newMover(i))
    const isNew = mover.pose === undefined
    const { goal: last, goes, off, drift } = mover
    if (isNew) {
      mover.walks = mover.walked = 1
      goes.fill(0)
      off.fill(0)
      drift.fill(0)
    } else if (seconds > 0) measure(mover, place, WALKS.has(wanted), seconds)
    mover.x = place.x
    mover.z = place.z
    const pose = mover.walks < HALT ? (HALTS[wanted] ?? wanted) : wanted
    Object.assign(goal, STANDING)
    if (WALKS.has(pose)) hurry(mover, goal, pose, time, seconds)
    else POSES[pose](time, goal)
    carryWeight(mover, goal, WALKS.has(pose), seconds)
    if (!far) live(i, mover, goal, pose, place, seconds)
    goal.turn += place.heading

    if (seconds !== this.#seconds) {
      this.#seconds = seconds
      for (let k = 0; k < COUNT; k++) setSwing(this.#swings[k]!, NAMES[k]!, seconds)
    }
    if (isNew) for (let k = 0; k < COUNT; k++) last[k] = goal[NAMES[k]!]
    // It turns by the shorter way.
    last[TURN]! += Math.round((goal.turn - last[TURN]! - off[TURN]!) / FULL_TURN) * FULL_TURN
    const hasChanged = !isNew && pose !== mover.pose
    const isExact = EXACT.has(pose)
    mover.pose = pose
    if (hasChanged && Math.abs(goal.leftToes - last[TOES]!) > 0.8) {
      drift[BOW]! += MOVES.seat.bow
      drift[LIFT]! += MOVES.seat.lift
    }
    for (let k = 0; k < COUNT; k++) {
      if (k === FLIPPERS && !isExact) trail(mover, goal)
      const name = NAMES[k]!
      const { stays, drifts, pulls, slows, most, fastest, windUp } = this.#swings[k]!
      const gap = goal[name] - last[k]!
      if (seconds > 0) {
        const isJump = hasChanged || (!isExact && Math.abs(gap) > fastest)
        const pace = isJump ? 0 : gap / seconds
        const change = pace - goes[k]!
        if (isJump) {
          off[k]! -= gap
          drift[k]! += goes[k]! - windUp * gap // not by how far it is off, which would add up when poses change to and fro
        } else if (!isExact) drift[k]! -= change - within(change, most)
        goes[k] = pace
        last[k] = goal[name]
        const from = off[k]!
        off[k] = stays * from + drifts * drift[k]!
        drift[k] = pulls * from + slows * drift[k]!
        if (SWINGS_OUT.has(name) && isPast(goal[name] + off[k]!, goal[name], drift[k]!)) drift[k]! *= -0.5
      }
      now[name] = last[k]! + off[k]!
    }
    now.hop = Math.max(0, now.hop) // not into the ground
    now.lids = far ? 0 : Math.max(now.lids, blinking(i, mover))
  }
}

/** The highest a flipper gets that goes past where it should be. */
const HIGHEST = 1.8
const SWINGS_OUT = new Set<keyof Stance>(["leftOut", "rightOut"])
/** Whether a flipper is on its way into the body or a hat, off which it bounces. */
const isPast = (out: number, goal: number, drift: number) =>
  drift < 0 ? out < 0 && goal >= 0 : out > HIGHEST && goal <= HIGHEST

/** Takes note of how fast it walks. */
function measure(mover: Mover, { x, z }: Place, isWalking: boolean, seconds: number) {
  const { starts, settles } = MOVES.weight
  const pace = isWalking ? Math.hypot(x - mover.x, z - mover.z) / seconds : 0
  if (pace > LEAP) return
  mover.walks += (pace - mover.walks) * Math.min(1, starts * seconds)
  mover.walked += (mover.walks - mover.walked) * Math.min(1, settles * seconds)
}

/** Walks, having walked so many tiles, or runs when it goes that fast. */
function hurry(mover: Mover, goal: Stance, pose: Pose, tiles: number, seconds: number) {
  const { from, all, longer, bow } = MOVES.run
  const runs = Math.min(1, Math.max(0, mover.walks - from) / (all - from))
  const stride = 1 + longer * runs
  mover.saved += mover.walks * seconds * (1 - 1 / stride)
  POSES[pose](tiles - mover.saved, goal)
  goal.leftStep *= stride
  goal.rightStep *= stride
  goal.bow += bow * runs
}

/** Its weight: it leans into setting out, stopping and corners, and steps from foot to foot when it turns on the spot. */
function carryWeight(mover: Mover, goal: Stance, isWalking: boolean, seconds: number) {
  const { weight, corner, shuffle } = MOVES
  const change = mover.walks - mover.walked
  goal.bow += Math.abs(change) * weight.bow
  if (goal.leftForward < 0.3) goal.leftForward -= change * weight.flippers
  if (goal.rightForward < 0.3) goal.rightForward -= change * weight.flippers
  const spin = speedOf(mover, TURN)
  if (isWalking) return void (goal.lean += within(spin * mover.walks * corner.lean, corner.most))
  if (goal.leftStep !== 0 || goal.leftToes !== 0 || goal.rightToes !== 0) return
  mover.turned += Math.abs(spin) * seconds
  const much = within(Math.max(0, Math.abs(spin) - shuffle.from), 1)
  const swing = Math.sin(mover.turned * shuffle.steps) * much
  goal.leftToes = Math.max(0, swing) * shuffle.toes
  goal.rightToes = Math.max(0, -swing) * shuffle.toes
  goal.lean -= swing * shuffle.lean
}

const speedOf = ({ goes, drift }: Mover, k: number) => goes[k]! + drift[k]!

/** The flippers are a moment behind the body, and fly out when it spins. */
function trail(mover: Mover, goal: Stance) {
  const { behind } = MOVES
  const lean = speedOf(mover, LEAN) * behind.lean
  const bow = speedOf(mover, BOW) * behind.bow
  const out = Math.min(0.12, Math.abs(speedOf(mover, TURN)) * behind.spin) - speedOf(mover, LIFT) * behind.lift
  goal.leftOut += out + lean
  goal.rightOut += out - lean
  goal.leftForward += bow
  goal.rightForward += bow
}

/** How far along something is that comes back every so often, for whoever is at this at its own pace. */
const beat = ({ seen, pace, phase }: Mover, every: number) => (seen * pace + phase) / every

/** What nobody thinks about: breathing, shifting its weight, looking around, flicking a flipper, and where the head goes. */
function live(i: number, mover: Mover, goal: Stance, pose: Pose, { heading, toward }: Place, seconds: number) {
  const { breath, shift, glance, flick, head } = MOVES
  mover.seen += seconds
  mover.ease += within((AT_EASE[pose] ?? 0) - mover.ease, seconds * 1.5)
  const ease = mover.ease * mover.size

  const breathes = Math.sin(beat(mover, breath.every) * FULL_TURN) * Math.min(1, mover.seen) * mover.size
  goal.stretch += breathes * breath.stretch
  goal.leftOut += breathes * breath.flippers
  goal.rightOut += breathes * breath.flippers

  const side = Math.sin(beat(mover, shift.every) * FULL_TURN)
  goal.lean += side * (1.5 - side * side * 0.5) * shift.lean * ease // it stays on one foot for a while

  // Only the right one, as the left one may hold something.
  const flicks = beat(mover, flick.every)
  const sinceFlick = (flicks % 1) * flick.every
  if (own(i, Math.floor(flicks)) < flick.chance)
    goal.rightOut += Math.abs(during(sinceFlick, 0, flick.lasts) * Math.sin(sinceFlick * 13)) * flick.out * ease

  // The head stays level, and looks at what the flippers do.
  const up = Math.max(goal.leftForward, goal.rightForward)
  goal.cock -= goal.lean * head.level
  goal.nod += within(-goal.bow * head.bow, 0.3) + Math.sin(within(up, 2.4) * 2) * head.down
  goal.look += within(goal.leftOut - goal.rightOut, 1.6) * head.side
  if (toward !== undefined) goal.look += within(shortest(toward - heading - goal.turn), 0.8) * head.other
  // Whoever has something up at its beak keeps still.
  const free = 1 - between(up, 0.95, 1.35)
  const looks = beat(mover, glance.every)
  const which = own(i, Math.floor(looks) + 0.5)
  if (which < glance.chance) {
    const since = (looks % 1) * glance.every
    const lasts = glance.lasts * (1 + which)
    const there = (between(since, 0, 0.35) - between(since, lasts, lasts + 0.5)) * ease * free
    const way = own(i, Math.floor(looks) + 0.25) * 2 - 1
    goal.look += (way + Math.sign(way)) * 0.5 * glance.look * there
    goal.nod += (which / glance.chance - 0.5) * 2 * glance.nod * there
  }
}

const shortest = (turn: number) => Math.atan2(Math.sin(turn), Math.cos(turn))

/** How far its eyes are shut for a blink, 0 to 1. */
function blinking(i: number, mover: Mover) {
  const { every, lasts } = MOVES.blink
  const blinks = beat(mover, every)
  const since = (blinks % 1) * every - own(i, Math.floor(blinks) + 0.75) * (every - lasts)
  return mover.seen > 0 ? Math.sqrt(during(since, 0, lasts)) : 0
}
