import { ESCALATOR, stepsAt } from "../sim/escalator"
import { curtainAt } from "../sim/play"
import { type Match, scoreOf, TARGETS, timeLeft } from "../sim/lounge"
import type { RoomName } from "../sim/rooms"
import type { Bits } from "./held"
import { BEAT } from "./poses"

/** How much rooms are enlarged after they are built: ROOM_SCALE in blender/build_all.py. */
const ENLARGED = 1.55
/** The Night Club's floor: how many tiles across and deep, the middle of the first, and how far apart they are, as in blender/rooms/nightClub.py. */
const FLOOR = { across: 6, deep: 4, x: -1.27, z: 1.51, apartX: 0.508, apartZ: 0.513, y: 0.057 }
/** How large each light is: a little more than the tile it covers, on all sides. */
const WIDE = { x: 0.464 * ENLARGED, y: 0.014 * ENLARGED, z: 0.469 * ENLARGED }
/** TILES there, so that the corners match. */
const TILE_COLORS = [0xf03ad0, 0xff9a1e, 0xffee2e, 0xc8f03a, 0xf0281e] as const

/** So many beats a second: slow enough that nothing ever flashes more than twice in one. */
const BEATS = BEAT / Math.PI

/** Lights up the floor in time with the dancers. On each beat every tile changes, and the stripes of color move on over it. */
function danceFloor(lights: Bits, time: number) {
  const beat = Math.floor(time * BEATS)
  for (let i = 0; i < FLOOR.across; i++)
    for (let k = 0; k < FLOOR.deep; k++) {
      if ((i === 0 || i === FLOOR.across - 1) && (k === 0 || k === FLOOR.deep - 1)) continue // the cut corners stay as they are
      const color = TILE_COLORS[(i * 2 + k * 3 + beat * 3) % TILE_COLORS.length]!
      const [x, z] = [(FLOOR.x + i * FLOOR.apartX) * ENLARGED, (FLOOR.z - k * FLOOR.apartZ) * ENLARGED]
      lights.add("light", color, x, FLOOR.y * ENLARGED, z, WIDE.x, WIDE.y, WIDE.z)
    }
}

/** The curtain of the Theater: its middle, how far it goes to either side, how high it hangs and how far down, as in blender/rooms/theater.py. */
const CURTAIN = { x: 0.55, z: -0.86, half: 2.6, bottom: 0.27, top: 1.65 }
/** How many folds each half of it has, and how much of its width is left when it is open. */
const [FOLDS, GATHERED] = [9, 0.17]

/** Two halves in folds, which move apart and together. */
function curtain(bits: Bits, time: number) {
  const { x, z, half, bottom, top } = CURTAIN
  const wide = (half * (1 - curtainAt(time) * (1 - GATHERED))) / FOLDS
  for (const side of [-1, 1])
    for (let k = 0; k < FOLDS; k++) {
      const across = x + side * (half - (k + 0.5) * wide)
      const color = k % 2 ? 0xc23a42 : 0xb02a34
      const [w, deep] = [Math.max(0.07, wide * 1.15) * ENLARGED, 0.13 * ENLARGED]
      bits.add("stick", color, across * ENLARGED, bottom * ENLARGED, z * ENLARGED, w, (top - bottom) * ENLARGED, deep)
    }
}

/** The Mall's escalators: how far to either side, where they start and end, how high they go and how wide a step is, as in blender/rooms/mall.py, and how much that is enlarged. */
const ESCALATORS = { x: 0.75, foot: 0.42, head: -0.74, up: 0.62, wide: 0.5, enlarged: 1.7 }

/** The steps go up on the left and down on the right, each with a yellow edge. */
function escalators(bits: Bits, time: number) {
  const { x, foot, head, up, wide, enlarged } = ESCALATORS
  const half = 0.5 / ESCALATOR.steps
  for (const side of [-1, 1])
    for (const share of stepsAt(time)) {
      const middle = side < 0 ? share : 1 - share
      // Those at the ends are partly under the floor already.
      const [front, back] = [Math.max(0, middle - half), Math.min(1, middle + half)]
      if (back <= front) continue
      const top = up * Math.min(1, middle) * enlarged - 0.006
      const [z, deep] = [foot + ((head - foot) * (front + back)) / 2, (foot - head) * (back - front)]
      bits.add("box", 0x5a626e, side * x * enlarged, top - 0.08, z * enlarged, wide * enlarged, 0.16, deep * enlarged)
      const edge = (z + deep / 2) * enlarged - 0.012
      bits.add("box", 0xd0b03a, side * x * enlarged, top - 0.01, edge, wide * enlarged, 0.026, 0.03)
    }
}

/**
 * Which bars of a digit are lit, from 0 to 9: the lowest bit is the one on top, the next ones go around to the right,
 * and the last is in the middle.
 */
const DIGITS = [0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f]
/**
 * Where the numbers over and under the targets are: their middles, and how high they are, as in
 * blender/rooms/danceLounge.py.
 */
const SCORES = { x: 0.82, y: 0.15, z: -1.829, high: 0.1 }
const COUNTDOWN = { x: 0.25, y: 1.51, z: -2.062, high: 0.22 }

/** Adds a number of two digits. */
function addNumber(bits: Bits, number: number, { x, y, z, high }: typeof SCORES) {
  const [half, thick] = [high / 2, high * 0.18]
  for (const [i, digit] of [Math.floor(number / 10) % 10, number % 10].entries())
    for (let bar = 0; bar < 7; bar++) {
      if (!((DIGITS[digit]! >> bar) & 1)) continue
      const isLevel = bar % 3 === 0
      const side = isLevel ? 0 : bar < 3 ? 1 : -1
      const up = bar === 0 ? half : bar === 3 ? -half : bar === 6 ? 0 : bar === 1 || bar === 5 ? half / 2 : -half / 2
      const [wide, tall] = isLevel ? [half, thick] : [thick, half]
      bits.add(
        "light",
        0xe8f0f4,
        (x + (i - 0.5) * high * 0.85 + side * half * 0.5) * ENLARGED,
        (y + up) * ENLARGED,
        z * ENLARGED,
        wide * ENLARGED,
        tall * ENLARGED,
        0.008,
      )
    }
}

/** The rings of a target, from the outside in. */
const RINGS = [0.34, 0.26, 0.18, 0.09]
/** How long one that is hit takes to tip, lies there, and stands up again, in seconds. */
const TIPS = { down: 0.15, stays: 0.8, up: 0.5 }

/** Six of the dancers below, by where each is under the glass, and its color. */
const DANCERS = [
  { x: -0.3, z: 0.8, color: 0x2f55c8 },
  { x: -0.06, z: 0.68, color: 0xd23b36 },
  { x: 0.24, z: 0.74, color: 0x2f9a48 },
  { x: -0.2, z: 1.02, color: 0xf08a28 },
  { x: 0.1, z: 0.96, color: 0xe870ad },
  { x: 0.34, z: 0.98, color: 0x2aa6b8 },
]

/**
 * The targets of the Dance Lounge with the score and the seconds that are left, and the dancers under the window in its
 * floor.
 */
function lounge(bits: Bits, time: number, match?: Match) {
  for (const [side, { x, up, z }] of TARGETS.entries()) {
    const ago = side < 2 && match ? scoreOf(match, side, time).ago : undefined
    const { down, stays } = TIPS
    // Hit below its middle, its top comes forward.
    const tip = ago === undefined ? 0 : Math.min(1, ago / down) * Math.max(0, 1 - Math.max(0, ago - stays) / TIPS.up)
    for (const [i, wide] of RINGS.entries()) {
      const color = i % 2 ? 0xffffff : side === 0 ? 0xd9323a : 0x2f56c8
      // Each ring lies on the one before.
      const [w, out, turn] = [wide * ENLARGED, i * 0.012 * ENLARGED, tip * 1.4]
      const [high, ahead] = [up * ENLARGED - Math.sin(turn) * out, z * ENLARGED + Math.cos(turn) * out]
      bits.add("ball", color, x * ENLARGED, high, ahead, w, w, 0.04, turn)
    }
    if (side < 2)
      addNumber(bits, match ? scoreOf(match, side, time).points : 0, { ...SCORES, x: SCORES.x * (side ? 1 : -1) })
  }
  const left = match ? Math.max(0, Math.ceil(timeLeft(match, time))) : 0
  addNumber(bits, 0, { ...COUNTDOWN, x: -COUNTDOWN.x })
  addNumber(bits, left, COUNTDOWN)
  for (const up of [-0.05, 0.05])
    bits.add("light", 0xe8f0f4, 0, (COUNTDOWN.y + up) * ENLARGED, COUNTDOWN.z * ENLARGED, 0.05, 0.05, 0.008)

  const beat = time * BEAT
  for (const [i, { x, z, color }] of DANCERS.entries()) {
    const [side, ahead] = [x + Math.sin(beat / 2 + i) * 0.025, z + Math.abs(Math.sin(beat)) * 0.02]
    const wide = (0.085 + Math.abs(Math.sin(beat)) * 0.02) * ENLARGED
    bits.add("stick", color, side * ENLARGED, 0.055 * ENLARGED, ahead * ENLARGED, wide, 0.003, wide)
    bits.add("stick", 0xf5a623, side * ENLARGED, 0.055 * ENLARGED, (ahead + 0.035) * ENLARGED, 0.05, 0.005, 0.05)
  }
}

const PARTS: Partial<Record<RoomName, (bits: Bits, time: number, match?: Match) => void>> = {
  danceLounge: lounge,
  nightClub: danceFloor,
  theater: curtain,
  mall: escalators,
}

/**
 * Adds what changes in a room itself, such as its lights, after so many seconds there, and with the last match at its
 * targets.
 */
export function addRoomParts(bits: Bits, room: RoomName, time: number, match: Match | undefined) {
  PARTS[room]?.(bits.from({ x: 0, y: 0, z: 0, heading: 0 }), time, match)
}
