import * as THREE from "three"
import type { Cast } from "../sim/cast"
import { between, LID, steered } from "../sim/pose"
import type { Pieces } from "./assets"
import type { Bits } from "./held"
import { addMop, addSplash, type Splash } from "./mop"
import type { Place } from "./penguins"
import { mopping } from "./poses"
import { ENLARGED, goldShine, type Inside } from "./roomParts"

// What moves on the Pirate Ship, as in blender/rooms/ship.py: the flag, the sail, a rope ladder, the wheel, the chest, the mop, and the sea.

/** Which way the one at the wheel looks, and the middle of the chest and which way that faces. */
const AHEAD = (65 * Math.PI) / 180
const CHEST = { x: 2.55, y: 0.34, z: -0.5, heading: (-38 * Math.PI) / 180, high: 0.16 }
const PUDDLE = { x: -2.42, y: 0.348, z: -0.8, heading: 0 }
const MOPPER = { x: -2.42, y: 0.34, z: -1.13, heading: 0 }
/** The flag's strips: how many there are and how wide each is. */
const STRIPS = { count: 10, wide: 0.1 }
const SPLASHES: Splash[] = [
  [-0.02, 0, 0.62, 0.36, 0.2],
  [0.3, 0.1, 0.24, 0.13, 1.2],
  [-0.24, 0.13, 0.26, 0.13, 2.6],
  [0.33, -0.1, 0.13, 0.08, 0.4],
]

const enlarged = ({ x, y, z, heading }: Place) => ({ x: x * ENLARGED, y: y * ENLARGED, z: z * ENLARGED, heading })

const restAt = (all: Cast["all"], activity: string) =>
  all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith(`${activity} `))?.rest

/** How far the lid of the chest is open, 0 to 1. */
function opened(all: Cast["all"]) {
  const time = restAt(all, "treasure")?.time ?? 0
  return between(time, LID.opens, LID.open) - between(time, LID.closes, LID.closed)
}

export function shipParts(bits: Bits, all: Cast["all"]) {
  const time = restAt(all, "mop")?.time ?? 0
  bits.from(enlarged(PUDDLE))
  for (const splash of SPLASHES) addSplash(bits, splash, mopping(time).puddle)
  addMop(bits, enlarged(MOPPER), time)
  bits.from(enlarged({ ...CHEST, y: CHEST.y + CHEST.high }))
  goldShine(bits, opened(all))
}

/** Each strip hangs on the one before it, away from the pole at the right, and turns a little later than that. */
function wave(pieces: Pieces, time: number) {
  const { x, z } = pieces.flag0!.position
  let [left, ahead] = [0, 0]
  for (let k = 0; k < STRIPS.count; k++) {
    const turn = (0.1 + 0.05 * k) * Math.sin(time * 2.1 - k * 0.62) + 0.12 * Math.sin(time * 0.37)
    const strip = pieces[`flag${k}`]!
    strip.position.set(x - left, strip.position.y, z + ahead)
    strip.rotation.y = turn
    left += Math.cos(turn) * STRIPS.wide * ENLARGED
    ahead += Math.sin(turn) * STRIPS.wide * ENLARGED
  }
}

const axis = new THREE.Vector3()
/** Tips a piece around a level line that somebody who looks that way has from left to right. */
const tip = (piece: THREE.Mesh, heading: number, angle: number) =>
  piece.quaternion.setFromAxisAngle(axis.set(Math.cos(heading), 0, -Math.sin(heading)), angle)

export function moveShip(pieces: Pieces, time: number, { all }: Inside) {
  wave(pieces, time)
  pieces.sail!.rotation.x = Math.sin(time * 0.9) * 0.035
  pieces.shroud!.rotation.x = Math.sin(time * 1.1 + 1) * 0.008
  const over = steered(restAt(all, "helm")?.time ?? 0)
  pieces.wheel!.quaternion.setFromAxisAngle(axis.set(Math.sin(AHEAD), 0, Math.cos(AHEAD)), over)
  tip(pieces.chestLid!, CHEST.heading, -opened(all) * 1.7)
  // The sea: lines that drift to and fro, and foam that comes and goes.
  pieces.wavesA!.position.x = Math.sin(time * 0.21) * 0.22
  pieces.wavesB!.position.x = Math.sin(time * 0.17 + 2) * 0.26
  const swell = Math.sin(time * 0.7)
  pieces.foam!.scale.set(1 + swell * 0.008, 1, 1 + swell * 0.02)
}
