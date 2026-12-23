import { TRICK_SECONDS } from "../sim/pets"
import type { Bits } from "./held"
import type { Place } from "./penguins"
import type { Offset } from "./poses"

// What pets like to do best. As in the original, each color has a toy of its own, which it gets out now and then.

const [RED, CREAM, WOOD, STEEL, BLACK, WHITE] = [0xd8322e, 0xfbeeb8, 0x9a6a40, 0x9aa0a8, 0x2c2c30, 0xffffff]
const [GREEN, TEAL, ICE] = [0x2f8a3c, 0x49b8a8, 0xbfe6f7]

/** From 0 up to 1 and back to 0 within each `every` seconds. */
const bounce = (time: number, every: number) => Math.abs(Math.sin((time / every) * Math.PI))

/**
 * Adds the toy, `size` large as it pops up or goes away, and says where the pet is meanwhile, seen from where it started.
 * `ease` goes from 0 to 1 at the start and back at the end, so that the pet leaves from there and comes back.
 */
type Trick = (bits: Bits, time: number, size: number, ease: number) => Offset

/** Knocks a beach ball up with its head, over and over. */
const beachBall: Trick = (bits, time, size) => {
  const up = 0.41 + bounce(time, 1) * 0.42
  for (let k = 0; k < 6; k++)
    bits.add(
      "wedge",
      k % 2 ? RED : CREAM,
      0,
      up,
      0,
      0.23 * size,
      0.23 * size,
      0.23 * size,
      time * 2.4,
      0.5,
      (k * Math.PI) / 3,
    )
  return { ahead: 0, up: Math.max(0, 0.5 - bounce(time, 1)) * 0.12 }
}

/** Is shot out of a cannon in a high arc, and hops back in. */
const cannon: Trick = (bits, time, size) => {
  const round = time % 3
  const recoil = round > 0.9 && round < 1.1 ? 0.05 : 0
  bits.add("stick", STEEL, 0, 0.05, -0.12 - recoil, 0.24 * size, 0.34 * size, 0.24 * size, 0.6)
  // The rim of its mouth, and the hole in that.
  bits.add("stick", STEEL, 0, 0.3 * size, 0.06 - recoil, 0.29 * size, 0.05 * size, 0.29 * size, 0.6)
  bits.add("stick", BLACK, 0, 0.3 * size, 0.06 - recoil, 0.22 * size, 0.054 * size, 0.22 * size, 0.6)
  for (const side of [-0.15, 0.15])
    bits.add("stick", WOOD, side + 0.02, 0.1 * size, -0.08, 0.2 * size, 0.04 * size, 0.2 * size, 0, 0, Math.PI / 2)
  if (round < 0.9) return { ahead: 0.02, up: 0.26 * size + Math.sin(time * 40) * 0.006 } // its fuse is burning
  if (round < 1.2)
    for (const k of [0, 1, 2]) bits.add("ball", WHITE, (k - 1) * 0.09, 0.42, 0.16, 0.16 * (1.2 - round) * 3)
  const flight = Math.min(1, (round - 0.9) / 0.9)
  if (flight < 1)
    return { ahead: 0.02 + flight * 0.75, up: 0.26 * (1 - flight) + 2.6 * flight * (1 - flight), tip: flight * 6.28 }
  const back = (round - 1.8) / 1.2
  return { ahead: 0.77 * (1 - back) + 0.02 * back, up: 0.26 * size * back ** 3 + bounce(back, 0.34) * 0.08 }
}

/** So fast something goes round once in the time a pet plays, so that it ends as it began. */
const ROUND = (Math.PI * 2) / TRICK_SECONDS

/** Goes round and round on a unicycle, wobbling. */
const unicycle: Trick = (bits, time, size, ease) => {
  const [angle, far] = [time * ROUND * 2, 0.3 * ease]
  const [side, ahead] = [Math.sin(angle) * far, Math.cos(angle) * far]
  const turn = angle + (Math.PI / 2) * ease
  /** Something round the wheel's middle, so wide and so thick. */
  const wheel = (color: number, wide: number, thick: number) =>
    bits.add(
      "stick",
      color,
      side + (Math.cos(turn) * thick) / 2,
      0.11 * size,
      ahead - (Math.sin(turn) * thick) / 2,
      wide * size,
      thick * size,
      wide * size,
      time * 5,
      turn,
      Math.PI / 2,
    )
  wheel(WOOD, 0.22, 0.026)
  wheel(WHITE, 0.17, 0.03)
  for (const spoke of [0, Math.PI / 3, (2 * Math.PI) / 3])
    bits.add("box", STEEL, side, 0.11 * size, ahead, 0.034 * size, 0.17 * size, 0.01, time * 5 + spoke, turn)
  for (const s of [-0.024, 0.024])
    bits.add(
      "stick",
      STEEL,
      side + Math.cos(turn) * s,
      0.1 * size,
      ahead - Math.sin(turn) * s,
      0.014,
      0.16 * size,
      0.014,
    )
  bits.add("box", BLACK, side, 0.26 * size, ahead, 0.08 * size, 0.025, 0.14 * size, 0, turn)
  return { side, ahead, up: 0.27 * size, turn, tip: Math.sin(time * 6) * 0.14 }
}

const PAINTS = [RED, 0xf2c62f, 0x3f9fd8, 0x4fae4a, 0xe870ad] as const

/** Paints a picture on an easel beside it, which gets another splash of color with each jump. */
const easel: Trick = (bits, time, size, ease) => {
  const [left, behind, turn] = [0.32, -0.06, -0.5]
  const [sin, cos] = [Math.sin(turn), Math.cos(turn)]
  /** Something on the easel: so far to the left on it, up, and in front of it. */
  const on = (side: number, up: number, front: number) =>
    [left + (side * cos + front * sin) * size, up * size, behind - (side * sin - front * cos) * size] as const
  for (const side of [-0.14, 0.14])
    bits.add("stick", WOOD, ...on(side, 0, 0.06), 0.022, 0.52 * size, 0.022, -0.12, turn)
  bits.add("stick", WOOD, ...on(0, 0, -0.14), 0.022, 0.5 * size, 0.022, 0.24, turn)
  bits.add("box", WHITE, ...on(0, 0.32, 0.035), 0.36 * size, 0.29 * size, 0.018, -0.12, turn)
  const done = Math.min(8, Math.floor(time / 0.9))
  for (let k = 0; k < done; k++) {
    const up = Math.cos(k * 1.7) * 0.085
    bits.add(
      "ball",
      PAINTS[k % 5]!,
      ...on(Math.sin(k * 2.4) * 0.12, 0.32 + up, 0.048 - up * 0.12),
      0.095 * size,
      0.075 * size,
      0.014,
      -0.12,
      turn,
    )
  }
  return { ahead: 0.14, side: -0.02, up: bounce(time, 0.9) * 0.13, turn: 1.9 * ease }
}

/** Blows bubbles, which rise and burst, and sways to that. */
const bubbles: Trick = (bits, time, size) => {
  bits.add("stick", GREEN, 0.1, 0.06, 0.16, 0.02, 0.15 * size, 0.02, 0.5)
  for (let k = 0; k < 7; k++) {
    const age = (time * 0.42 + k / 7) % 1
    const across = 0.05 + 0.1 * age
    const [side, ahead] = [0.1 + Math.sin(k * 2.1 + time) * 0.16 * age, 0.24 + Math.cos(k * 1.3) * 0.2 * age]
    bits.add("ball", k % 2 ? ICE : 0xe9d5f7, side, 0.22 + age * 0.85, ahead, across * size * (age > 0.94 ? 1.5 : 1))
  }
  return { ahead: 0, up: bounce(time, 0.7) * 0.03, tip: Math.sin(time * 4.5) * 0.2 }
}

/** Rolls to and fro in a little green wagon. */
const wagon: Trick = (bits, time, size, ease) => {
  const side = Math.sin(time * 1.6) * 0.36 * ease
  bits.add("box", GREEN, side, 0.1 * size, 0, 0.4 * size, 0.04, 0.26 * size)
  for (const edge of [-1, 1]) {
    bits.add("box", GREEN, side, 0.14 * size, edge * 0.125 * size, 0.4 * size, 0.09 * size, 0.02)
    bits.add("box", GREEN, side + edge * 0.19 * size, 0.14 * size, 0, 0.02, 0.09 * size, 0.25 * size)
    for (const along of [-0.13, 0.13]) {
      const wheel = (color: number, wide: number, thick: number) =>
        bits.add(
          "stick",
          color,
          side + along * size,
          0.055 * size,
          edge * 0.15 * size - thick / 2,
          wide,
          thick,
          wide,
          Math.PI / 2,
        )
      wheel(BLACK, 0.12 * size, 0.024)
      wheel(WHITE, 0.07 * size, 0.03)
    }
  }
  bits.add("stick", STEEL, side + 0.2 * size, 0.1 * size, 0, 0.018, 0.24 * size, 0.018, 0, 0, -1)
  return { ahead: 0, side, up: 0.12 * size, tip: Math.cos(time * 1.6) * 0.1 }
}

/** Bounces high on a trampoline. */
const trampoline: Trick = (bits, time, size) => {
  const high = bounce(time, 0.85)
  const sag = high < 0.25 ? (0.25 - high) * 0.12 : 0
  bits.add("stick", 0xe870ad, 0, 0.075 * size, 0, 0.48 * size, 0.03, 0.48 * size)
  bits.add("stick", BLACK, 0, 0.075 * size + 0.015, 0, 0.4 * size, 0.018, 0.4 * size)
  for (let k = 0; k < 4; k++) {
    const a = (k + 0.5) * (Math.PI / 2)
    bits.add("stick", STEEL, Math.sin(a) * 0.2 * size, 0, Math.cos(a) * 0.2 * size, 0.022, 0.08 * size, 0.022)
  }
  return {
    ahead: 0,
    up: 0.1 - sag + high * 0.5,
    turn: Math.floor(time / 0.85) % 3 === 2 ? ((time / 0.85) % 1) * 6.28 : 0,
  }
}

/** Rides a skateboard round in a circle, and leaps with it now and then. */
const skateboard: Trick = (bits, time, size, ease) => {
  const [angle, far] = [time * ROUND * 3, 0.34 * ease]
  const [side, ahead] = [Math.sin(angle) * far, Math.cos(angle) * far]
  const turn = angle + (Math.PI / 2) * ease
  const leap = Math.max(0, Math.sin(time * ROUND * 4.5)) ** 3 * 0.2
  const [sin, cos] = [Math.sin(turn), Math.cos(turn)]
  bits.add("box", 0x6cc42e, side, 0.06 * size + leap, ahead, 0.16 * size, 0.018, 0.44 * size, 0, turn)
  for (const along of [-0.14, 0.14])
    bits.add(
      "stick",
      WHITE,
      side + (sin * along + cos * 0.06) * size,
      0.03 * size + leap,
      ahead + (cos * along - sin * 0.06) * size,
      0.05 * size,
      0.12 * size,
      0.05 * size,
      0,
      turn,
      Math.PI / 2,
    )
  return { side, ahead, up: 0.07 * size + leap, turn: turn + 1.2 * ease }
}

/** Skates figures of eight on a patch of ice. */
const skating: Trick = (bits, time, size, ease) => {
  bits.add("stick", ICE, 0, 0.002, 0, 0.95 * size, 0.006, 0.62 * size)
  const at = (t: number) => [Math.sin(t * ROUND * 2) * 0.32 * ease, Math.sin(t * ROUND * 4) * 0.17 * ease] as const
  const [[side, ahead], [nextSide, nextAhead]] = [at(time), at(time + 0.05)]
  // Twice round on the spot now and then.
  const spin = Math.min(1, Math.max(0, (time % 4.5) - 2.9) / 0.9) * Math.PI * 4
  return {
    side,
    ahead,
    up: 0.01,
    turn: Math.atan2(nextSide - side, nextAhead - ahead) * ease + spin,
    tip: Math.cos(time * 1.5) * 0.16,
  }
}

/** Tries out what it has invented: a propeller on a cap, which lifts it off the ground. */
const propeller: Trick = (bits, time, size, ease) => {
  const up = (0.3 + Math.sin(time * 1.4) * 0.12) * ease
  const side = Math.sin(time * 0.9) * 0.14 * ease
  bits.add("ball", TEAL, side, up + 0.235, 0, 0.17 * size, 0.09 * size, 0.17 * size)
  bits.add("stick", STEEL, side, up + 0.26, 0, 0.018, 0.09 * size, 0.018)
  for (const turn of [0, Math.PI / 2])
    bits.add("box", RED, side, up + 0.35, 0, 0.3 * size, 0.012, 0.04, 0, time * 19 + turn)
  return { ahead: 0, side, up, tip: Math.sin(time * 1.4 + 1) * 0.12 }
}

/** By the numbers of the colors: FURS in props.ts. */
const TRICKS = [beachBall, cannon, unicycle, easel, bubbles, wagon, trampoline, skateboard, skating, propeller]

/** Adds the toy of a pet that has been playing with it for `time` seconds, and says where the pet is meanwhile. */
export function addTrick(bits: Bits, place: Place, color: number, time: number): Offset {
  const ends = Math.min(time, TRICK_SECONDS - time)
  const size = Math.max(0.01, Math.min(1, ends / 0.35))
  const share = Math.min(1, Math.max(0, ends / 0.8))
  const at = TRICKS[color % TRICKS.length]!(bits.from(place), time, size, share * share * (3 - 2 * share))
  // Down on the ground again before the toy goes.
  return { ...at, up: at.up * size, ahead: at.ahead * size, side: (at.side ?? 0) * size, tip: (at.tip ?? 0) * size }
}
