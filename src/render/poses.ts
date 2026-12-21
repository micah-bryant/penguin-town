import type { Pose } from "../sim/pose"

/** Standing upright. Angles are in radians, distances in tiles. */
export const STANDING = {
  /** Turns all of it away from where it is heading. */
  turn: 0,
  lift: 0,
  /** The body: forward, toward its left, and taller. */
  bow: 0,
  lean: 0,
  stretch: 0,
  /** Flippers: away from the body, and toward the front. */
  leftOut: 0,
  leftForward: 0,
  rightOut: 0,
  rightForward: 0,
  /** Feet: toward the front, and toes up. */
  leftStep: 0,
  leftToes: 0,
  rightStep: 0,
  rightToes: 0,
}

/** How a penguin holds itself. */
export type Stance = typeof STANDING

const FULL_TURN = Math.PI * 2
const STEPS_PER_TILE = 3
/** A throw repeats after this many seconds. */
const THROW_SECONDS = 3
/** When the ball is picked up, let go of, and lands. */
const SCOOP = 0.5
const RELEASE = 1.05
const LANDING = 1.6

const clamp = (share: number) => Math.min(1, Math.max(0, share))

/** Goes from 0 to 1 and back as `t` goes from `start` to `end`, and is 0 outside. */
function during(t: number, start: number, end: number): number {
  return t <= start || t >= end ? 0 : Math.sin((Math.PI * (t - start)) / (end - start))
}

function waddle(steps: number, stance: Stance) {
  const swing = Math.sin(steps * FULL_TURN)
  stance.lean = -swing * 0.13
  stance.leftStep = swing * 0.06
  stance.leftToes = Math.max(0, swing) * 0.5
  stance.rightStep = -swing * 0.06
  stance.rightToes = Math.max(0, -swing) * 0.5
}

function sit(stance: Stance) {
  stance.lift = -0.025
  stance.leftStep = stance.rightStep = 0.1
  stance.leftToes = stance.rightToes = 1.2
  stance.leftOut = stance.rightOut = 0.15
}

/** One flipper up beside the head, wagging. */
function wave(t: number, start: number, end: number): number {
  return t > start && t < end ? 1.5 + Math.sin((t - start) * FULL_TURN * 4) * 0.3 : 0
}

/** The dance from the original game: a waddling turn, two big circles, a wave on each side and two bows. */
function dance(time: number, stance: Stance) {
  const t = time % 8
  if (t < 2.6) {
    waddle(t * 2.3, stance)
    stance.turn = (-FULL_TURN / 2) * (clamp((t - 0.5) / 0.5) + clamp((t - 2) / 0.5)) // it stays turned away for a second
  } else if (t < 4.7) {
    const circle = ((t - 2.6) / 2.1) * FULL_TURN * 2
    stance.lean = Math.sin(circle) * 0.3
    stance.bow = 0.1 - Math.cos(circle) * 0.14
    stance.stretch = Math.cos(circle) * 0.1
    stance.leftForward = stance.rightForward = 0.95 // the tips meet in front of the belly
    stance.leftOut = stance.rightOut = -1.1
  } else if (t < 6.1) {
    stance.leftOut = wave(t, 4.9, 5.4)
    stance.rightOut = wave(t, 5.6, 6.1)
    stance.lean = -during(t, 4.9, 5.4) * 0.12 + during(t, 5.6, 6.1) * 0.12
  } else {
    const right = during(t, 6.1, 6.6)
    const left = during(t, 6.8, 7.3)
    stance.turn = right * 0.8 - left * 0.8 - during(t, 7.4, 8) * 2.7
    stance.bow = stance.leftForward = stance.rightForward = (right + left) * 1.25 // flippers hang to the floor
  }
}

/** Bends right down for snow, stands up with the flipper back and high, and sweeps it across the body. */
function throwSnowball(time: number, stance: Stance) {
  const t = time % THROW_SECONDS
  if (t < 0.7) {
    stance.bow = 1.25
    stance.leftForward = 1.25
  } else if (t < RELEASE - 0.1) {
    stance.bow = -0.1
    stance.leftOut = 1.5
    stance.leftForward = -0.5
  } else if (t < 1.35) {
    stance.bow = 0.35
    stance.leftOut = t < RELEASE + 0.08 ? 0 : -1.1
    stance.leftForward = t < RELEASE + 0.08 ? 1.7 : 0.9
  }
}

/** How far a musician has turned, and tipped the instrument, in time with the music. */
export function rocking(time: number) {
  return { turn: Math.sin(time * 2.2) * 0.35, tip: Math.sin(time * 4.4) * 0.3 }
}

/** Where something is, seen from a penguin. All but `ahead` and `up` can be left out. */
export interface Offset {
  ahead: number
  up: number
  /** Toward the penguin's left. */
  side?: number
  turn?: number
  /** Raises what is at the penguin's left and lowers what is at its right. */
  tip?: number
  size?: number
}

/** The two maracas, shaken in turn. */
export function maracasAt(time: number): Offset[] {
  return [1, -1].map((side) => ({
    ahead: 0.16,
    side: side * 0.2,
    up: 0.24 + side * Math.sin(time * 9) * 0.05,
    tip: -side * 0.35,
  }))
}

/** Where the snowball of a throw is: in the snow, up in the flipper, on its way, or a puff where it lands. */
export function snowballAt(time: number, distance: number): Offset | undefined {
  const t = time % THROW_SECONDS
  if (t < SCOOP || t > LANDING + 0.25) return undefined
  if (t < 0.7) return { ahead: 0.33, up: 0.06, side: 0.16 }
  if (t < RELEASE) return { ahead: -0.06, up: 0.5, side: 0.26 }
  const way = (t - RELEASE) / (LANDING - RELEASE)
  if (way < 1) return { ahead: distance * way, up: 0.5 - way * 0.25 + 1.6 * way * (1 - way), side: 0.26 * (1 - way) }
  return { ahead: distance, up: 0.25, size: 1.8 * (1 - (t - LANDING) / 0.25) }
}

/**
 * How each pose looks. Each function changes a stance that starts as STANDING.
 * `time` is seconds in the pose, or tiles walked for walking.
 */
export const POSES: Record<Pose, (time: number, stance: Stance) => void> = {
  stand() {},
  walk: (tiles, stance) => waddle(tiles * STEPS_PER_TILE, stance),
  sit: (_, stance) => sit(stance),
  wave(time, stance) {
    stance.leftOut = wave(time % 4, 0, 1.5)
  },
  dance,
  throw: throwSnowball,
  eat(time, stance) {
    sit(stance)
    const bite = during(time % 3, 0, 1.2)
    stance.leftForward = 0.5 + bite * 1.3
    stance.leftOut = -0.3 - bite * 0.3
    stance.rightForward = 0.5
    stance.bow = 0.08 + during(time % 0.6, 0, 0.6) * 0.06
  },
  drink(time, stance) {
    sit(stance)
    const sip = during(time % 4, 1, 2.4)
    stance.leftForward = 0.8 + sip * 0.7
    stance.leftOut = -0.35
    stance.bow = -sip * 0.16
  },
  doze(time, stance) {
    sit(stance)
    stance.bow = -0.22 + Math.sin(time * 1.6) * 0.03
    stance.stretch = Math.sin(time * 1.6) * 0.03
  },
  pet(time, stance) {
    stance.bow = 0.4
    stance.leftForward = 0.7 + Math.sin(time * 6) * 0.25
  },
  play(time, stance) {
    const beat = Math.sin(time * 9)
    stance.leftForward = 0.9 + beat * 0.3
    stance.rightForward = 0.9 - beat * 0.3
    stance.leftOut = stance.rightOut = -0.2
    stance.lean = Math.sin(time * 4.5) * 0.08
  },
  strum(time, stance) {
    stance.turn = rocking(time).turn
    stance.lean = rocking(time).tip * 0.5
    stance.leftOut = 0.1 + rocking(time).tip * 0.6
    stance.leftForward = 0.85
    stance.rightForward = 0.75
    stance.rightOut = -0.35 + Math.sin(time * 13) * 0.2
  },
  blow(time, stance) {
    stance.turn = rocking(time).turn
    stance.bow = -0.08 + Math.sin(time * 4.4) * 0.14
    stance.stretch = Math.sin(time * 4.4) * 0.04
    stance.leftForward = stance.rightForward = 0.8
    stance.leftOut = stance.rightOut = -0.1
  },
  shake(time, stance) {
    const beat = Math.sin(time * 9)
    waddle(time * 0.7, stance)
    stance.leftForward = 1 + beat * 0.3
    stance.rightForward = 1 - beat * 0.3
    stance.leftOut = stance.rightOut = 0.25
  },
  sway(time, stance) {
    stance.lean = Math.sin(time * 3) * 0.12
    stance.leftOut = 0.5 + Math.sin(time * 3) * 0.4
    stance.rightOut = 0.5 - Math.sin(time * 3) * 0.4
  },
  swing(time, stance) {
    const strike = during(time % 0.9, 0, 0.9)
    stance.bow = 0.45 - strike * 0.55
    stance.leftForward = stance.rightForward = 0.7 + strike * 1.5
    stance.leftOut = stance.rightOut = -0.3
  },
  pedal(time, stance) {
    const push = Math.sin(time * 8)
    stance.bow = 0.2
    stance.leftForward = stance.rightForward = 0.8
    stance.leftStep = 0.06 + push * 0.05
    stance.rightStep = 0.06 - push * 0.05
    stance.leftToes = stance.rightToes = 0.4
  },
  /** Riding a skateboard or a surfboard: knees bent, flippers out for balance. */
  board(time, stance) {
    stance.lift = -0.02
    stance.bow = 0.12
    stance.lean = Math.sin(time * 2.5) * 0.1
    stance.leftOut = 0.7 + Math.sin(time * 2.5) * 0.2
    stance.rightOut = 0.7 - Math.sin(time * 2.5) * 0.2
    stance.leftStep = 0.05
    stance.rightStep = -0.05
  },
  skate(time, stance) {
    const push = Math.sin(time * 5)
    stance.bow = 0.15
    stance.lean = push * 0.16
    stance.leftStep = push * 0.08
    stance.rightStep = -push * 0.08
    stance.leftOut = stance.rightOut = 0.35
  },
}
