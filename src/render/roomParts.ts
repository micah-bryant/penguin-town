import { type Cast, currentStep } from "../sim/cast"
import { ESCALATOR, stepsAt } from "../sim/escalator"
import { doorAt } from "../sim/fishing"
import { BASKETBALL, basketballAt, gameOf, ON_THE_FLOOR } from "../sim/hoops"
import { curtainAt } from "../sim/play"
import { type Match, scoreOf, TARGETS, timeLeft } from "../sim/lounge"
import type { RoomName } from "../sim/rooms"
import type { Visitors } from "../sim/visitors"
import type { Bits } from "./held"
import { BEAT } from "./poses"
import type { Place } from "./penguins"

/** Those in a room, and the match in the Dance Lounge. */
type Inside = Pick<Visitors, "all" | "lounge">

/** How much rooms are enlarged after they are built: ROOM_SCALE in blender/build_all.py. */
const ENLARGED = 1.55
/** The Night Club's floor: how many tiles across and deep, the middle of the first, and how far apart they are, as in blender/rooms/nightClub.py. */
const FLOOR = { across: 6, deep: 4, x: -1.475, z: 1.55, apartX: 0.53, apartZ: 0.513, y: 0.057 }
/** How large each light is: a little more than the tile it covers, on all sides. */
const WIDE = { x: 0.484 * ENLARGED, y: 0.014 * ENLARGED, z: 0.469 * ENLARGED }
/** TILES there, so that the corners match. */
const TILE_COLORS = [0xe432d4, 0xf08a1e, 0xffee2e, 0xb8f82a, 0xdc1410] as const
/** The same around the lamp under each tile, and right over it. */
const PALER = [
  [0xf02cf0, 0xff28ff],
  [0xfa941c, 0xffa61e],
  [0xfff63a, 0xffff5c],
  [0xccfa34, 0xdcff3c],
  [0xf00c0a, 0xff0404],
] as const

type Point = [x: number, y: number, z: number]

/** So many beats a second: slow enough that nothing ever flashes more than twice in one. */
const BEATS = BEAT / Math.PI

/** Lights up the floor in time with the dancers. On each beat every tile changes, and the stripes of color move on over it. */
function danceFloor(lights: Bits, time: number) {
  const beat = Math.floor(time * BEATS)
  for (let i = 0; i < FLOOR.across; i++)
    for (let k = 0; k < FLOOR.deep; k++) {
      const color = (i * 2 + k * 3 + beat * 3) % TILE_COLORS.length
      const [x, y, z] = [FLOOR.x + i * FLOOR.apartX, FLOOR.y, FLOOR.z - k * FLOOR.apartZ].map(
        (at) => at * ENLARGED,
      ) as Point
      // Which way the middle of the floor is from a cut corner, or 0.
      const isCorner = (i === 0 || i === FLOOR.across - 1) && (k === 0 || k === FLOOR.deep - 1)
      const [right, ahead] = isCorner ? [i === 0 ? 1 : -1, k === 0 ? -1 : 1] : [0, 0]
      if (isCorner) lights.add("halfLight", TILE_COLORS[color]!, x, y, z, -right * WIDE.x, WIDE.y, -ahead * WIDE.z)
      else lights.add("light", TILE_COLORS[color]!, x, y, z, WIDE.x, WIDE.y, WIDE.z)
      for (const [n, paler] of PALER[color]!.entries()) {
        const [wide, up] = [(n ? 0.56 : 0.76) * (isCorner ? 0.66 : 1), (0.007 + n * 0.001) * ENLARGED]
        const [side, before] = [right * 0.19 * WIDE.x, ahead * 0.19 * WIDE.z]
        lights.add("glow", paler, x + side, y + up, z + before, WIDE.x * wide, 0.002, WIDE.z * wide)
      }
    }
}

/**
 * A door on a hinge: the middle of its foot, which way it faces when it is closed, how large it is, whether the hinge is on
 * its left (-1) or on its right (1), and how far it turns, in the sizes of the scripts in blender/rooms.
 */
interface Door extends Place {
  wide: number
  high: number
  hinge: -1 | 1
  turns: number
}
/** From how near somebody has a door wide open, and from how far off it starts to open, in tiles. */
const OPENED = { near: 0.9, far: 1.35 }

/** How far a door is open for whoever is nearest on the way through it, 0 to 1. */
function openFor(all: Cast["all"], { x, z }: Door): number {
  const far = all.map(({ rest, fromX, fromZ, toX, toZ, progress }) =>
    rest
      ? Infinity
      : Math.hypot(fromX + (toX - fromX) * progress - x * ENLARGED, fromZ + (toZ - fromZ) * progress - z * ENLARGED),
  )
  return Math.min(1, Math.max(0, (OPENED.far - Math.min(...far)) / (OPENED.far - OPENED.near)))
}

/** Has what is added next go with a door that is so far open, seen from the middle of its foot. */
function onDoor(bits: Bits, { x, y, z, heading, wide, hinge, turns }: Door, open: number) {
  const [half, turned] = [(hinge * wide) / 2, heading - open * turns]
  bits.from({
    x: (x + (Math.cos(heading) - Math.cos(turned)) * half) * ENLARGED,
    y: y * ENLARGED,
    z: (z - (Math.sin(heading) - Math.sin(turned)) * half) * ENLARGED,
    heading: turned,
  })
}

/** The Night Club's door, on its step, as in blender/rooms/nightClub.py, and the colors of its boards, from the lowest up. */
const CLUB_DOOR: Door = {
  x: -2.575,
  y: 0.12,
  z: -1.475,
  heading: (49.4 * Math.PI) / 180,
  wide: 0.6,
  high: 1.12,
  hinge: 1,
  turns: 1.75,
}
const BOARDS = [0xcfcab0, 0xc8c3aa, 0xc0bba2, 0xb7b29a, 0xaeaa93, 0xa5a18c, 0x9c9985]

/** Pale, with an orange star. It swings out of the room for whoever comes or goes. */
function clubDoor(bits: Bits, all: Cast["all"]) {
  onDoor(bits, CLUB_DOOR, openFor(all, CLUB_DOOR))
  const [wide, board] = [CLUB_DOOR.wide * ENLARGED, (CLUB_DOOR.high / BOARDS.length) * ENLARGED]
  for (const [k, color] of BOARDS.entries())
    bits.add("box", color, 0, (k + 0.5) * board, 0, wide, board - 0.012, k % 2 ? 0.055 : 0.06)
  bits.add("box", 0x84878e, 0, 0.2, 0, wide * 0.94, 0.37, 0.075)
  for (const right of [-0.36, 0.36])
    for (const height of [0.09, 0.31]) bits.add("ball", 0xc8ccd2, right, height, 0.04, 0.045)
  bits.add("ball", 0x55575e, -0.36, 0.7, 0.05, 0.07)
  for (const [color, size] of [
    [0xb86a10, 1.14],
    [0xf0a01e, 1],
  ] as const)
    for (let k = 0; k < 5; k++)
      bits.add("cone", color, 0, 1.05, 0.09 - size / 22, size / 5, size / 3, 0.06, 0, 0, (k * Math.PI * 2) / 5)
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

/** The Ski Lodge's fishing door and its cuckoo clock, by the middle of that, as in blender/rooms/skiLodge.py. */
const DOOR: Door = { x: 1.65, y: 0.1, z: -2.13, heading: 0, wide: 0.52, high: 1.1, hinge: -1, turns: 1.7 }
const CLOCK = { x: 2.95, y: 1.52, z: 0.98, heading: (8 * Math.PI) / 180 }
/** How often the cuckoo comes out, how long for, and how often it calls. */
const CUCKOO = { every: 30, first: 12, lasts: 4.5, calls: 3 }

/** Its colors: the edges of its window and its panel are darker than the rest, and the panel is paler. */
const GREEN = { leaf: 0x8a9f58, edge: 0x55683a, panel: 0x9cb06e }

/**
 * A door with a half-round window, a panel and a golden knob on either side, as `door_leaf` in blender/gear.py with its hinge
 * on the left. It is added where `onDoor` says.
 */
function windowedDoor(bits: Bits, { wide, high }: Door, { leaf, edge, panel }: typeof GREEN) {
  const at = (
    side: number,
    up: number,
    w: number,
    tall: number,
    deep: number,
    color: number,
    form: "box" | "ball" | "disc" = "box",
  ) => bits.add(form, color, side * ENLARGED, up * ENLARGED, 0, w * ENLARGED, tall * ENLARGED, deep * ENLARGED)
  const [sill, pane, knob] = [high * 0.71, wide * 0.49, wide * 0.37]
  at(0, high / 2, wide + 0.01, high + 0.01, 0.04, leaf)
  // A round window through it, whose lower half is behind a board, with a hill in the snow.
  at(0, sill, pane + 0.055, pane + 0.055, 0.07, edge, "disc")
  at(0, sill, pane, pane, 0.074, 0xcfeafa, "disc")
  at(pane * 0.1, sill, pane * 0.72, pane * 0.5, 0.077, 0x8fb5a0, "disc")
  at(0, sill - pane / 3, wide * 0.64, pane * 0.67, 0.08, leaf)
  at(0, sill, wide * 0.66, 0.022, 0.09, edge)
  at(0, high * 0.27, wide * 0.62, high * 0.34, 0.07, edge)
  at(0, high * 0.27, wide * 0.62 - 0.03, high * 0.34 - 0.03, 0.076, panel)
  at(knob, high * 0.48, 0.055, 0.13, 0.06, 0xd9a83a)
  at(knob, high * 0.49, 0.05, 0.05, 0.13, 0xd9a83a, "ball")
}

function lodge(bits: Bits, time: number) {
  onDoor(bits, DOOR, doorAt(time))
  windowedDoor(bits, DOOR, GREEN)

  bits.from({ x: CLOCK.x * ENLARGED, y: CLOCK.y * ENLARGED, z: CLOCK.z * ENLARGED, heading: CLOCK.heading })
  const swing = Math.sin(time * Math.PI) * 0.05
  const swinging = (side: number, up: number, w: number, tall: number, deep: number) =>
    bits.add("box", 0xd9a83a, side * ENLARGED, up * ENLARGED, 0.031, w * ENLARGED, tall * ENLARGED, deep * ENLARGED)
  swinging(swing / 2, -0.24, 0.012, 0.2, 0.012)
  swinging(swing, -0.35, 0.07, 0.07, 0.02)
  const t = (time - CUCKOO.first + CUCKOO.every) % CUCKOO.every
  const out = Math.min(1, Math.max(0, Math.min(t, CUCKOO.lasts - t) / 0.3))
  if (time < CUCKOO.first || out === 0) return
  const nod = Math.max(0, Math.sin((t / CUCKOO.lasts) * CUCKOO.calls * Math.PI * 2)) * 0.02
  const ahead = (0.05 + out * 0.12) * ENLARGED
  bits.add("ball", 0x3f8fd0, 0, (0.15 - nod) * ENLARGED, ahead, 0.11, 0.11, 0.15)
  bits.add("cone", 0xf0a02e, 0, (0.15 - nod) * ENLARGED, ahead + 0.06, 0.04, 0.07, 0.04, Math.PI / 2)
}

/** The three fitting rooms of the Sport Shop: the middle of their front and which way that faces, how far apart they are, how
 * wide each is, and how high up the curtains hang, as in blender/rooms/sportShop.py. */
const FITTING_ROOMS = { x: -2.5, z: -1.15, heading: (65 * Math.PI) / 180, apart: 0.6, wide: 0.56, top: 1.39 }
/** How many folds each curtain has, and how much of its width is left when it is open. */
const PLEATS = { count: 5, gathered: 0.22 }
/** How near to its curtain somebody is when it is wide open, and how much farther away when it is closed, before it and behind. */
const OPENS = { near: 0.17, before: 0.35, behind: 0.13 }

/** Curtains that open for whoever goes in or out, and sway while somebody changes behind them. */
function fittingRooms(bits: Bits, time: number, all: Cast["all"]) {
  const { heading, apart, wide, top } = FITTING_ROOMS
  const [x, z] = [FITTING_ROOMS.x * ENLARGED, FITTING_ROOMS.z * ENLARGED]
  const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
  bits.from({ x, y: 0, z, heading })
  for (const room of [-1, 0, 1]) {
    const middle = room * apart * ENLARGED
    let [open, sway] = [0, 0]
    for (const walker of all) {
      const { toX, toZ, rest, outing } = walker
      if (!rest || !outing!.hangout.key.startsWith("change")) continue
      const side = (toX - x) * cos - (toZ - z) * sin
      if (Math.abs(side - middle) > 0.2) continue
      const far = (toX - x) * sin + (toZ - z) * cos
      open = Math.min(1, Math.max(0, 1 - (Math.abs(far) - OPENS.near) / (far > 0 ? OPENS.before : OPENS.behind)))
      if (currentStep(walker)!.stay!.hidden) sway = 0.02
    }
    const each = ((1 - open * (1 - PLEATS.gathered)) * wide * ENLARGED) / PLEATS.count
    for (let k = 0; k < PLEATS.count; k++) {
      const side = middle + (wide * ENLARGED) / 2 - (k + 0.5) * each
      const ahead = Math.sin(time * 9 + k * 1.3) * sway
      const color = k % 2 ? 0x93382f : 0xa8453a
      bits.add("stick", color, side, 0.02, ahead, Math.max(0.09, each * 1.2), top * ENLARGED, 0.12)
    }
  }
}

/** The ball with its two seams, which rolls as it goes. */
function basketball(bits: Bits, time: number, all: Cast["all"]) {
  const game = gameOf(
    all.filter(({ outing }) => outing?.hangout.key.startsWith("hoops")),
    time,
  )
  const { x, y, z } = game ? basketballAt(game.time, game.began) : ON_THE_FLOOR
  const size = 2 * BASKETBALL
  bits.from({ x: 0, y: 0, z: 0, heading: 0 })
  bits.add("ball", 0xe8762c, x, y, z, size)
  bits.add("stick", 0x3a2a24, x, y, z, size * 1.02, 0.008, size * 1.02, z * 6)
  bits.add("stick", 0x3a2a24, x, y, z, size * 1.02, 0.008, size * 1.02, z * 6 + Math.PI / 2)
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

const PARTS: Partial<Record<RoomName, (bits: Bits, time: number, inside: Inside) => void>> = {
  danceLounge: (bits, time, inside) => lounge(bits, time, inside.lounge?.match),
  nightClub(bits, time, { all }) {
    danceFloor(bits, time)
    clubDoor(bits, all)
  },
  theater: curtain,
  mall: escalators,
  skiLodge: lodge,
  sportShop(bits, time, { all }) {
    fittingRooms(bits, time, all)
    basketball(bits, time, all)
  },
}

/** Adds what changes in a room itself, such as its lights, after so many seconds there, or for those who are in it. */
export function addRoomParts(bits: Bits, room: RoomName, time: number, inside: Inside) {
  PARTS[room]?.(bits.from({ x: 0, y: 0, z: 0, heading: 0 }), time, inside)
}
