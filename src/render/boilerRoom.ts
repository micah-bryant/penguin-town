import { firedFor } from "../sim/boilerRoom"
import { type Cast, currentStep } from "../sim/cast"
import { between, RUMMAGE, STOKING } from "../sim/pose"
import type { Bits } from "./held"
import { during, mopping, shoveling } from "./poses"
import { ENLARGED } from "./roomParts"

// What moves in the Boiler Room, as in blender/rooms/boilerRoom.py: the shovel, the fire, the gauge, the valve, steam, the puddle, the
// mop, and the drawers. Its door is in roomParts.ts.

/** Where one stands to stoke, facing the coal, and to mop. */
const STOKER = { x: -1.975, z: 1.25, heading: (53 * Math.PI) / 180 }
const MOPPER = { x: -1.3, z: 0.95, heading: (-105 * Math.PI) / 180 }
/** The middle of the gauge's face, of the valve, and of the puddle. */
const GAUGE = { x: -2.75, y: 1.4, z: 0.754 }
const VALVE = { x: -2.7, y: 0.32, z: 0.81, heading: (-38 * Math.PI) / 180 }
const PUDDLE = { x: -1.72, z: 0.8 }
/** Where steam gets out of the brass pipe, where that drips, and the chimney's mouth. */
const STEAM = { x: -2.09, y: 1.79, z: 0.65 }
const DRIPS = { x: -1.83, y: 1.77, z: 0.56 }
const CHIMNEY = { x: -2.68, y: 2.6, z: 0.45 }
/** The lower edge of the lamp, and how far down and wide its light can be seen in the air. */
const LAMP = { x: 0.42, y: 1.5, z: -1.42, down: 0.85, wide: 2.7 }
const DRAWERS = { x: [0.785, 1.455], y: 0.175, z: -1.65, wide: 0.572, high: 0.24, opens: 0.19 }
/** Where the fire is, seen from whoever stokes and has turned to it, and where the coal, in tiles. */
const FIRE = { up: 0.6, ahead: 0.98 }
const HEAP = { up: 0.09, ahead: 0.5 }
/** The needle of the gauge while the boiler is cold and too hot, how far that is turned to its left. */
const NEEDLE = { cold: 1.2, hot: -1.9 }
const [COAL, HANDLE, IRON] = [0x23252e, 0x8a5a34, 0x9fb0c0]
const [SMOKE, WHITE, GREEN] = [0x9a9ea8, 0xffffff, 0x6fa07c]
/** Water, from its edge inward. */
const [EDGE, WATER, SHINE] = [0x8fb3d3, 0xc3dbf0, 0xf2f8fd]
/** The puddle in splashes: how far to its right and toward the viewer each is, how wide and long, and how it is turned. */
const SPLASHES = [
  [-0.04, -0.06, 0.6, 0.42, 0.3],
  [0.28, 0.1, 0.24, 0.13, 1.2],
  [0.02, 0.23, 0.3, 0.14, 2.6],
  [0.38, -0.07, 0.17, 0.09, 0.4],
  [0.26, 0.24, 0.13, 0.07, 2],
] as const
/** The same of the one where the drops fall, which stays there while the others are mopped up. */
const UNDER_DRIPS = [0.36, 0.24, 2.4] as const
const FLAMES = [0xff8420, 0xffb52e, 0xfff0a8]

const placed = ({ x, z, heading }: typeof STOKER) => ({ x: x * ENLARGED, y: 0, z: z * ENLARGED, heading })
const facingFront = ({ x, y, z }: { x: number; y: number; z: number }) => ({
  x: x * ENLARGED,
  y: y * ENLARGED,
  z: z * ENLARGED,
  heading: 0,
})

/** How hot the boiler is after two have been at it for so long, 0 to 1, and how hard steam hisses out. */
export function firing(time = 0) {
  const { round, rounds, loads, load, lands, turns, hisses, turned, cooled } = STOKING
  const t = time > 0 && time < round * rounds ? time % round : 0
  const thrown = Array.from({ length: loads }, (_, k) => between(t, k * load + lands, (k + 1) * load + 0.1))
  const heat = thrown.reduce((sum, each) => sum + each / loads, 0) - between(t, hisses + 0.5, cooled)
  const hiss = between(t, hisses - 0.4, hisses) - between(t, turned, cooled)
  // It ends as it began, as each quarter of a turn looks the same.
  return { heat, hiss, turned: between(t, turns, turned) * Math.PI * 1.5 }
}

/** A cloud of a few balls, the `k`th of several. */
function puff(bits: Bits, color: number, side: number, up: number, ahead: number, size: number, k: number) {
  if (size <= 0.01) return
  bits.add("ball", color, side, up, ahead, size)
  for (const i of [0, 1, 2]) {
    const turn = k * 1.7 + i * 2.1
    const each = size * (0.72 - i * 0.12)
    bits.add("ball", color, side + Math.cos(turn) * size * 0.4, up + Math.sin(turn) * size * 0.34, ahead + 0.01, each)
  }
}

/** The shovel, which stands in the coal while nobody has it, what is on it, and the fire and the smoke from that. */
function stoking(bits: Bits, time: number, all: Cast["all"]) {
  const stoker = all.find(({ rest }) => rest?.pose === "stoke")
  const since = stoker && (currentStep(stoker)!.stay!.offset ?? time - stoker.rest!.time)
  const { push, held, swing, turn, isLoaded, flown, burns } = shoveling(since === undefined ? 0 : time - since)
  const place = placed(STOKER)
  bits.from({ ...place, heading: place.heading + turn })
  const up = HEAP.up - push * 0.03 + held * 0.14 + swing * 0.32
  const ahead = HEAP.ahead + push * 0.03 + held * 0.15 - swing * 0.06
  const lean = -(0.35 + push * 0.4 + held * 1.15 + swing * 0.4)
  bits.add("stick", HANDLE, 0.03, up, ahead, 0.032, 0.4, 0.032, lean)
  bits.add("box", IRON, 0.03, up, ahead, 0.15, 0.17, 0.02, lean)
  if (isLoaded) bits.add("ball", COAL, 0.03, up + 0.035, ahead, 0.13, 0.09, 0.13)
  if (flown !== undefined) {
    const arc = 0.35 * flown * (1 - flown)
    bits.add("ball", COAL, 0.03, up + 0.035 + (FIRE.up - up) * flown + arc, ahead + (FIRE.ahead - ahead) * flown, 0.11)
  }
  if (burns === undefined) return
  // It flares up in the opening, and smoke comes out of the chimney.
  bits.from({ ...place, heading: place.heading + shoveling(STOKING.throws).turn })
  const flare = during(Math.sqrt(burns), 0, 1)
  for (const k of [-1, 0, 1])
    for (const [i, color] of FLAMES.entries()) {
      const high = flare * (0.42 - Math.abs(k) * 0.1 + Math.sin(time * 19 + k * 2) * 0.04) * (1 - i * 0.27)
      bits.add("flame", color, 0.03 + k * 0.09, FIRE.up - 0.05, FIRE.ahead - i * 0.03, high * 0.8, high, high * 0.8)
    }
  bits.from(facingFront(CHIMNEY))
  for (const k of [0, 1, 2, 3]) {
    const size = during(burns, k * 0.1, 0.7 + k * 0.1) * (0.3 - k * 0.04)
    puff(bits, SMOKE, Math.sin(k * 2.4) * 0.08, burns * (0.8 - k * 0.15), Math.cos(k * 2.4) * 0.05, size, k)
  }
}

/** The needle of the gauge, the valve, and the steam: a little of it always, and a lot when that is turned. */
function boiler(bits: Bits, time: number, all: Cast["all"]) {
  const { heat, hiss, turned } = firing(firedFor(all, time))
  const needle = NEEDLE.cold + (NEEDLE.hot - NEEDLE.cold) * heat + Math.sin(time * 9) * (0.03 + heat * 0.05)
  bits.from(facingFront(GAUGE))
  bits.add(
    "box",
    0xc8202a,
    -Math.sin(needle) * 0.045,
    Math.cos(needle) * 0.045,
    0.002,
    0.018,
    0.15,
    0.008,
    0,
    0,
    needle,
  )
  bits.add("ball", 0x5a3a2a, 0, 0, 0.004, 0.04, 0.04, 0.02)

  // Two crossed bars with a knob at each end.
  bits.from({ ...facingFront(VALVE), heading: VALVE.heading })
  bits.add("ball", GREEN, 0, 0, 0, 0.21, 0.21, 0.11)
  for (const quarter of [0.25, 0.75, 1.25, 1.75]) {
    const lean = quarter * Math.PI - turned
    const [side, up] = [-Math.sin(lean), Math.cos(lean)]
    bits.add("box", GREEN, side * 0.09, up * 0.09, 0, 0.085, 0.15, 0.06, 0, 0, lean)
    bits.add("ball", GREEN, side * 0.17, up * 0.17, 0, 0.1, 0.1, 0.075)
    bits.add("ball", 0x9cc7a3, side * 0.17, up * 0.17, 0.034, 0.045, 0.045, 0.02)
  }

  bits.from(facingFront(STEAM))
  for (const k of [0, 1, 2, 3]) {
    const t = (time * 0.3 + k / 4) % 1
    const size = during(t, -0.3, 1) * (0.16 + (k % 2) * 0.07)
    puff(bits, WHITE, Math.sin(t * 7 + k * 2) * 0.06 + t * 0.06, t * 0.95, 0, size, k)
  }
  if (hiss === 0) return
  for (let k = 0; k < 14; k++) {
    const t = (time * 1.5 + k / 14) % 1
    const [side, out] = [Math.sin(k * 2.4) * t * 0.3, Math.cos(k * 2.4) * t * 0.22]
    puff(bits, WHITE, side, t * 0.95, out, hiss * (0.07 + during(t, 0, 1.1) * 0.22), k)
  }
}

/** The puddle, drops that fall into it, and the mop, which stands in its bucket while nobody has it. */
function puddle(bits: Bits, time: number, all: Cast["all"]) {
  const mopper = all.find(({ rest }) => rest?.pose === "mop")
  const { out, leaning, puddle: size, side } = mopping(mopper?.rest!.time ?? 0)
  bits.from({ x: PUDDLE.x * ENLARGED, y: 0.009, z: PUDDLE.z * ENLARGED, heading: 0 })
  const splash = (x: number, z: number, wide: number, long: number, turn: number) => {
    bits.add("splash", EDGE, x, 0, z, wide * size + 0.025, 1, long * size + 0.025, 0, turn)
    bits.add("splash", WATER, x, 0.004, z, wide * size, 1, long * size, 0, turn)
    const [left, back] = [x - wide * size * 0.12, z - long * size * 0.12]
    bits.add("splash", SHINE, left, 0.008, back, wide * size * 0.4, 1, long * size * 0.22, 0, 0.5)
  }
  for (const [x, z, wide, long, turn] of SPLASHES) splash(x * size, z * size, wide, long, turn)
  // A drop runs together at the pipe, falls, and makes a ring.
  const t = (time % 2.4) / 2.4
  const [x, z] = [(DRIPS.x - PUDDLE.x) * ENLARGED, (DRIPS.z - PUDDLE.z) * ENLARGED]
  splash(x, z, ...UNDER_DRIPS)
  const top = DRIPS.y * ENLARGED
  const fallen = Math.min(1, Math.max(0, (t - 0.45) / 0.25))
  const drop = 0.055 * Math.min(1, t / 0.4)
  if (fallen < 1) bits.add("ball", WATER, x, top * (1 - fallen ** 2), z, drop, drop * (1.2 + fallen), drop)
  else bits.add("splash", SHINE, x, 0.012, z, (t - 0.7) * 0.9 * size, 1, (t - 0.7) * 0.6 * size)

  bits.from(placed(MOPPER))
  // From the bucket at its left to the puddle before it, over the rim, and upright before it while it rests.
  const [left, ahead] = [0.45 * (1 - out) + side, -0.12 + out * (0.62 - leaning * 0.2)]
  const up = 0.08 * (1 - out) + during(out, 0, 1) * 0.2 + 0.02 * out
  const lean = -out * (0.68 - leaning * 0.46)
  bits.add("stick", HANDLE, left, up, ahead, 0.03, 0.56, 0.03, lean, 0, side * 1.2 - out * 0.25) // past its head
  for (const k of [-1, 0, 1])
    bits.add("ball", 0xe8e4d8, left + k * 0.05 * out, up + 0.01, ahead + 0.01, 0.1, 0.07, 0.13, 0, k * -0.4 * out)
}

/** The lowest drawers of the cabinets, which open for whoever looks for a paper there. */
function drawers(bits: Bits, all: Cast["all"]) {
  const { x, y, z, wide, high, opens } = DRAWERS
  const add = (color: number, side: number, up: number, ahead: number, w: number, tall: number, deep: number) =>
    bits.add(
      "box",
      color,
      side * ENLARGED,
      up * ENLARGED,
      ahead * ENLARGED,
      w * ENLARGED,
      tall * ENLARGED,
      deep * ENLARGED,
    )
  for (const middle of x) {
    const seeker = all.find(
      ({ rest, outing, toX }) =>
        rest && outing!.hangout.key.startsWith("rummage ") && Math.abs(toX - middle * ENLARGED) < 0.2,
    )
    const time = seeker?.rest!.time ?? 0
    const open = between(time, RUMMAGE.opens, RUMMAGE.open) - between(time, RUMMAGE.closes, RUMMAGE.closed)
    const out = open * opens
    bits.from(facingFront({ x: middle, y, z }))
    // Its front, as drawer_front in the script.
    add(0x8fc096, 0, 0, out - 0.004, wide, high, 0.04)
    add(0x5f9a6c, 0, 0, out + 0.004, wide - 0.024, high - 0.024, 0.036)
    const [r, long] = [0.062 * ENLARGED, 0.24 * ENLARGED]
    bits.add("stick", 0xc9cedb, long / 2, 0.014 * ENLARGED, (out + 0.034) * ENLARGED, r, long, r, 0, 0, Math.PI / 2)
    for (const side of [-0.105, 0.105]) add(0x9da2b6, side, 0.014, out + 0.026, 0.04, 0.06, 0.03)
    if (out < 0.01) continue
    for (const side of [-1, 1]) add(0x3c6f4a, side * 0.255, -0.02, out - 0.18, 0.014, 0.18, 0.36)
    for (let k = 0; k < 6; k++) {
      const tone = [0xece8dc, 0xd9d2bd, 0xe4dfd0][k % 3]!
      add(tone, (k % 2) * 0.012 - 0.006, (k % 3) * 0.008 - 0.012, out - 0.05 - k * 0.05, 0.46, 0.18, 0.026)
    }
  }
}

/** Adds all of it after so many seconds, or as those who are in the room have it. */
export function boilerParts(bits: Bits, time: number, all: Cast["all"]) {
  bits.from(facingFront(LAMP))
  bits.add("beam", 0x1a1917, 0, 0, 0, LAMP.wide * ENLARGED, LAMP.down * ENLARGED, LAMP.wide * ENLARGED)
  stoking(bits, time, all)
  boiler(bits, time, all)
  puddle(bits, time, all)
  drawers(bits, all)
}
