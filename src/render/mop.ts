import type { Bits } from "./held"
import type { Place } from "./penguins"
import { during, mopping } from "./poses"

// A mop and the puddle that it takes up, for whoever is at `mop` in a room.

/** Water, from its edge inward. */
const [EDGE, WATER, SHINE] = [0x8fb3d3, 0xc3dbf0, 0xf2f8fd]
const [HANDLE, THREADS] = [0x8a5a34, 0xe8e4d8]

/** A puddle in splashes: how far to its right and toward the viewer each is, how wide and long, and how it is turned. */
export type Splash = readonly [x: number, z: number, wide: number, long: number, turn: number]

/** Adds one, `size` as large as it was at first. */
export function addSplash(bits: Bits, [x, z, wide, long, turn]: Splash, size: number) {
  bits.add("splash", EDGE, x, 0, z, wide * size + 0.025, 1, long * size + 0.025, 0, turn)
  bits.add("splash", WATER, x, 0.004, z, wide * size, 1, long * size, 0, turn)
  const [left, back] = [x - wide * size * 0.12, z - long * size * 0.12]
  bits.add("splash", SHINE, left, 0.008, back, wide * size * 0.4, 1, long * size * 0.22, 0, 0.5)
}

/** Adds the mop of whoever mops there, in the bucket at the left of that place while nobody has it. */
export function addMop(bits: Bits, mopper: Place, time: number) {
  const { out, leaning, side } = mopping(time)
  bits.from(mopper)
  // From the bucket to the puddle before it, over the rim, and upright before it while it rests.
  const [left, ahead] = [0.45 * (1 - out) + side, -0.12 + out * (0.62 - leaning * 0.2)]
  const up = 0.08 * (1 - out) + during(out, 0, 1) * 0.2 + 0.02 * out
  const lean = -out * (0.68 - leaning * 0.46)
  bits.add("stick", HANDLE, left, up, ahead, 0.03, 0.56, 0.03, lean, 0, side * 1.2 - out * 0.25) // past its head
  for (const k of [-1, 0, 1])
    bits.add("ball", THREADS, left + k * 0.05 * out, up + 0.01, ahead + 0.01, 0.1, 0.07, 0.13, 0, k * -0.4 * out)
}
