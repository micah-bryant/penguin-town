import type * as THREE from "three"
import { CANNON, petInRound, SHOT, shotAt } from "../sim/cannon"
import type { Cast } from "../sim/cast"
import type { Pieces } from "./assets"
import { slideLift } from "./goldenLift"
import type { Bits } from "./held"
import { ENLARGED, openFor } from "./roomParts"

// What moves on the Rooftop, placed as in blender/rooms/rooftop.py.

/** Before the lift, how it is turned, and from how near its door is open and starts to open, in tiles. Guests come and go 0.68 off, inside
 * the lift, where it has to be shut. */
const LIFT = { x: -2.96, y: 0, z: -0.24, turn: 72, near: 0.3, far: 0.66 }

/** The lift opens, the air bed drifts on the pool, and the cannon sinks a little as it fires. */
export function moveRooftop(pieces: Pieces, time: number, all: Cast["all"]) {
  slideLift(pieces, LIFT, openFor(all, LIFT, LIFT))
  const { airBed, cannon } = pieces
  const start = (airBed!.userData["start"] ??= airBed!.position.clone()) as THREE.Vector3
  airBed!.position.set(
    start.x + Math.sin(time * 0.23) * 0.07,
    start.y + Math.sin(time * 1.1) * 0.008,
    start.z + Math.sin(time * 0.17 + 1) * 0.06,
  )
  airBed!.rotation.y = Math.sin(time * 0.19) * 0.12
  const since = shotAt(time) - SHOT.fires
  const squash = since > 0 && since < 1.2 ? Math.sin(since * 11) * Math.exp(-since * 4) * 0.16 : 0
  cannon!.scale.set(1 + squash * 0.4, 1 - squash, 1 + squash * 0.4)
}

/** For how many seconds the smoke hangs in the air. */
const SMOKE = 2.4

/** Smoke that puffs out of the cannon, rises and thins out, without a flash. */
function smoke(bits: Bits, time: number) {
  const t = (shotAt(time) - SHOT.fires) / SMOKE
  if (t <= 0 || t >= 1) return
  const spread = 1 - (1 - t) ** 3
  for (let k = 0; k < 16; k++) {
    const [turn, far] = [k * 2.4, spread * (0.1 + 0.32 * ((k * 0.618) % 1))]
    const up = CANNON.y * ENLARGED + spread * (0.12 + 0.42 * ((k * 0.37) % 1))
    const wide = Math.min(1, t * 9) * (1 - t) ** 0.8 * (0.2 + 0.12 * Math.sin(k * 5))
    const [x, z] = [CANNON.x * ENLARGED + Math.sin(turn) * far, CANNON.z * ENLARGED + Math.cos(turn) * far]
    bits.add("ball", k % 3 ? 0xeceef4 : 0xc4c6d0, x, up, z, wide)
  }
}

/** Small puffs that it leaves behind on its way up, so that one's eye can follow it. */
function trail(bits: Bits, time: number) {
  const now = shotAt(time)
  if (now < SHOT.fires || now > SHOT.there + 1) return
  for (let k = 0; k < 14; k++) {
    // One each 0.18 seconds, which stays where it was let out and thins out.
    const born = SHOT.fires + 0.25 + k * 0.18
    const age = now - born
    if (age < 0 || age > 1.2 || born > SHOT.there) continue
    const { x, y, z } = petInRound(born, { x: 0, y: 0, z: 0, heading: 0 })
    const wide = 0.15 * Math.min(1, age * 8) * (1 - age / 1.2) ** 0.7
    bits.add("ball", 0xf4f6fc, x * ENLARGED, y * ENLARGED, z * ENLARGED, wide)
  }
}

/** The pool's water, as LEVEL in the script. */
const WATER = -0.03

/** Rings that widen around everybody in the pool. */
function ripples(bits: Bits, time: number, all: Cast["all"]) {
  for (const { rest, outing, toX, toZ } of all) {
    if (!rest || !outing!.hangout.key.startsWith("swim ")) continue
    for (const k of [0, 1]) {
      const t = (time * 0.45 + k / 2) % 1
      const far = 0.17 + t * 0.16
      for (let i = 0; i < 16; i++) {
        const turn = (i / 16) * Math.PI * 2
        const [side, ahead] = [toX + Math.sin(turn) * far, toZ + Math.cos(turn) * far]
        bits.add("light", 0xd2fbff, side, WATER * ENLARGED + 0.004, ahead, far * 0.4, 0.003, 0.018 * (1 - t), 0, turn)
      }
    }
  }
}

export function rooftopParts(bits: Bits, time: number, all: Cast["all"]) {
  smoke(bits, time)
  trail(bits, time)
  ripples(bits, time, all)
}
