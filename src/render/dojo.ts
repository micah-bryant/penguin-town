import * as THREE from "three"
import { type Cast, currentStep } from "../sim/cast"
import { HONOR } from "../sim/pose"
import { type Pieces, setLamp } from "./assets"
import type { Bits } from "./held"
import { ENLARGED } from "./roomParts"

// What moves in the Dojo, as in blender/rooms/dojo.py: its three great doors, and the light behind the stones of the wall with the waves.

/** The middle of each door's foot. */
const DOORS = [
  { name: "water", x: 0, z: -2.2 },
  { name: "fire", x: -2.776, z: -0.318 },
  { name: "snow", x: 2.776, z: -0.318 },
]
/** How far each leaf turns, away from the room, and from how near somebody has a door open, in tiles. */
const [TURNS, NEAR] = [1.4, 1.6]

/** How far a door is open for somebody who has been before it for so many seconds, 0 to 1. */
export const openedAt = (time: number) =>
  THREE.MathUtils.smoothstep(Math.min(time - HONOR.opens, HONOR.shut - time) / HONOR.takes, 0, 1)

/** Opens each door for a while for whoever bows before it. */
export function moveDojo(pieces: Pieces, all: Cast["all"]) {
  setLamp(1) // the daylight, which is made of the same as the light of a lamp
  pieces["shafts"]!.castShadow = false
  for (const { name, x, z } of DOORS) {
    const guest = all.find(
      (each) =>
        each.rest &&
        currentStep(each)?.stay?.pose === "honor" &&
        Math.hypot(each.toX - x * ENLARGED, each.toZ - z * ENLARGED) < NEAR,
    )
    const open = guest ? openedAt(guest.rest!.time) * TURNS : 0
    pieces[`${name}Left`]!.rotation.y = open
    pieces[`${name}Right`]!.rotation.y = -open
  }
}

/** Behind the stones on both sides of the door: from where to where, seen from the middle, how high up, and how far before the wall. */
const CRACKS = { from: 0.56, to: 2.34, low: 0.08, high: 0.51, z: -2.179 }
/** How many streaks of light there are on each side, and how many seconds one takes to run from the door to the corner. */
const STREAKS = { count: 2, lasts: 9 }
/** From the outside of a streak to its middle: how wide it is, and its color. */
const SHADES = [
  { wide: 0.5, color: 0x45cbdc },
  { wide: 0.32, color: 0x74e4ee },
  { wide: 0.15, color: 0xc8fbff },
]

/** Streaks that move along behind the stones, so that light runs through all the cracks between them. */
export function crackLight(bits: Bits, time: number) {
  const { from, to, low, high, z } = CRACKS
  for (const side of [-1, 1])
    for (let k = 0; k < STREAKS.count; k++) {
      const middle = from - 0.25 + ((time / STREAKS.lasts + k / STREAKS.count) % 1) * (to - from + 0.5)
      for (const [i, { wide, color }] of SHADES.entries()) {
        const [start, end] = [Math.max(from, middle - wide / 2), Math.min(to, middle + wide / 2)]
        if (end <= start) continue
        const [x, y] = [(side * (start + end)) / 2, (low + high) / 2]
        const [w, h] = [(end - start) * ENLARGED, (high - low) * ENLARGED]
        bits.add("light", color, x * ENLARGED, y * ENLARGED, (z + i * 0.002) * ENLARGED, w, h, 0.004)
      }
    }
}
