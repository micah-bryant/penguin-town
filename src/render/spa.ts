import type { Cast } from "../sim/cast"
import type { Pieces } from "./assets"
import { slideLift } from "./goldenLift"
import type { Bits } from "./held"
import { SPRINT, sprinting } from "./poses"
import { ENLARGED, openFor, sitterAt } from "./roomParts"

// What moves in the Spa when somebody uses it, placed as in blender/rooms/spa.py.

/** Before the lift, how it is turned, and from how near its door is open and starts to open, in tiles: later than where one vanishes in it. */
const LIFT = { x: -3, y: 0.16, z: -1.04, turn: 77, near: 0.4, far: 0.8 }

/** The lift opens for whoever comes or goes. */
export const moveSpa = (pieces: Pieces, all: Cast["all"]) => slideLift(pieces, LIFT, openFor(all, LIFT, LIFT))

/** The belts of the treadmills: the middle of each, how high it is, and how far it reaches to both ends. */
const BELTS = [-2.13, -1.1].map((x) => ({ x, y: 0.112, z: 0.98, front: 0.5, back: 0.4 }))
/** The bars on a belt: how far apart they are, and how many go by until it stands still, so that nothing jumps when one starts anew. */
const BARS = { apart: 0.17, gone: 36 }
/** How long a belt runs on after whoever was on it has slipped, in seconds. */
const RUNS_ON = 3.5

/** How far a belt has run, 0 to 1 of all of its way: as fast as its runner steps, and slower and slower without. */
export function beltAt(time: number) {
  const t = time % SPRINT.ends
  const { steps } = sprinting(Math.min(t, SPRINT.slips))
  const before = 0.01
  const all = sprinting(SPRINT.slips).steps
  const speed = (all - sprinting(SPRINT.slips - before).steps) / before
  const on = Math.min(1, Math.max(0, t - SPRINT.slips) / RUNS_ON)
  return (steps + speed * RUNS_ON * (on - on ** 2 / 2)) / (all + (speed * RUNS_ON) / 2)
}

function belts(bits: Bits, all: Cast["all"]) {
  for (const { x, y, z, front, back } of BELTS) {
    const rest = sitterAt(all, { x, z })?.rest
    const gone = rest?.pose === "sprint" ? (beltAt(rest.time) * BARS.gone) % 1 : 0
    const long = front + back
    for (let k = 0; (k + gone) * BARS.apart < long; k++) {
      const at = (k + gone) * BARS.apart
      const wide = 0.028 * Math.min(1, at / 0.02, (long - at) / 0.02)
      const [side, up, ahead] = [x, y + 0.001, z - back + at].map((each) => each * ENLARGED) as [number, number, number]
      bits.add("box", 0x6c7076, side, up, ahead, 0.35 * ENLARGED, 0.004 * ENLARGED, wide * ENLARGED)
    }
  }
}

/** Under the head of the shower, how high that is, and the floor below it. */
const SHOWER = { x: 2.88, y: 0.125, z: -1.78, high: 1.29 }
/** Where one stands in it. */
const UNDER = { x: 2.87, z: -1.74 }

/** Drops in short streaks that fall while somebody showers, and rings where they land. */
function water(bits: Bits, time: number, all: Cast["all"]) {
  if (!sitterAt(all, UNDER)) return
  const falls = (SHOWER.high - SHOWER.y) * ENLARGED
  for (let k = 0; k < 30; k++) {
    const t = (time * 1.15 + k * 0.618) % 1
    const [turn, far] = [k * 2.4, 0.13 * Math.sqrt((k + 0.5) / 30) * (1 + t * 0.5)]
    const [x, z] = [SHOWER.x * ENLARGED + Math.sin(turn) * far, SHOWER.z * ENLARGED + Math.cos(turn) * far]
    const long = Math.min(0.17, (1 - t) * falls, t * falls + 0.02)
    bits.add("stick", k % 3 ? 0x8fdcf4 : 0xe4faff, x, SHOWER.high * ENLARGED - t * falls, z, 0.014, long, 0.014)
  }
  for (let k = 0; k < 5; k++) {
    const t = (time * 0.7 + k / 5) % 1
    const [turn, far] = [k * 2.4 + Math.floor(time * 0.7 + k / 5), 0.16]
    const [x, z] = [SHOWER.x * ENLARGED + Math.sin(turn) * far, SHOWER.z * ENLARGED + Math.cos(turn) * far]
    bits.add("glow", 0xb4ecfb, x, SHOWER.y * ENLARGED, z, 0.03 + 0.09 * t, 0.012 * (1 - t), 0.03 + 0.09 * t)
  }
}

export function spaParts(bits: Bits, time: number, all: Cast["all"]) {
  belts(bits, all)
  water(bits, time, all)
}
