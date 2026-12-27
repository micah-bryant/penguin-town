import * as THREE from "three"
import type { Cast } from "../sim/cast"
import { type Pieces, setLamp } from "./assets"
import { ENLARGED, openFor } from "./roomParts"

// What moves by itself in the Sport Shop, as in blender/rooms/sportShop.py: its door, and the curtains of its three fitting rooms.

/** The middle of the foot of the door, from how near somebody has it wide open and from how far off it starts to open, and how far
 * it turns, out of the room. */
const SPORT_DOOR = { x: 1.7, y: 0, z: -2.2 }
const OPENED = { near: 0.7, far: 1.15 }
const TURNS = 1.5

/** The middle of the front of the fitting rooms and which way that faces, and how far apart they are. */
const FITTING_ROOMS = { x: -2.2, z: -0.925, heading: (68 * Math.PI) / 180, apart: 0.62 }
/** How near to its curtain somebody is when it is wide open, and how much farther away when it is closed, before it and behind. */
const OPENS = { near: 0.17, before: 0.35, behind: 0.13 }
/** How much of its width is left of a curtain that is open, how much deeper its folds are then, and how far the last one, which nobody
 * uses, always is. */
const [GATHERED, DEEPER, AJAR] = [0.24, 1.7, 0.3]
/** How far a curtain swings while somebody changes behind it, for each unit from its rail down. */
const SWAYS = 0.022

/** Moves the pieces of its model after so many seconds, for those who are in it. */
export function moveSportShop(pieces: Pieces, time: number, all: Cast["all"]) {
  setLamp(1) // the light in the air, which is made of the same as that of a lamp
  pieces["haze"]!.castShadow = false
  pieces["door"]!.rotation.y = openFor(all, SPORT_DOOR, OPENED) * TURNS
  const { heading, apart } = FITTING_ROOMS
  const [x, z] = [FITTING_ROOMS.x * ENLARGED, FITTING_ROOMS.z * ENLARGED]
  const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
  for (const [k, ajar] of [0, 0, AJAR].entries()) {
    let [open, isChanging] = [ajar, false]
    for (const { toX, toZ, rest, outing } of all) {
      if (!rest || !outing!.hangout.key.startsWith("change")) continue
      const side = (toX - x) * cos - (toZ - z) * sin
      if (Math.abs(side - (k - 1) * apart * ENLARGED) > 0.2) continue
      const far = (toX - x) * sin + (toZ - z) * cos
      const { near, before, behind } = OPENS
      open = THREE.MathUtils.clamp(1 - (Math.abs(far) - near) / (far > 0 ? before : behind), open, 1)
      isChanging ||= outing!.hangout.steps[outing!.step]!.stay!.hidden === true
    }
    hang(pieces[`curtain${k}`]!, open, isChanging ? Math.sin(time * 9) * SWAYS : 0)
  }
}

const [ALONG, BACK] = [1, -1].map((way) => new THREE.Matrix4().makeRotationY(way * FITTING_ROOMS.heading))
const SHAPED = new THREE.Matrix4()
/** How high up the rails are. */
const RAIL = 1.37

/** Draws a curtain to its right as far as it is `open`, which makes its folds deeper, and has it swing out from its rail. */
function hang(curtain: THREE.Mesh, open: number, swings: number) {
  const [wide, deep] = [1 - open * (1 - GATHERED), 1 + open * (DEEPER - 1)]
  SHAPED.set(wide, 0, 0, 0, 0, 1, 0, 0, 0, -swings, deep, swings * RAIL * ENLARGED, 0, 0, 0, 1)
  const { x, y, z } = curtain.position
  curtain.matrix.makeTranslation(x, y, z).multiply(ALONG!).multiply(SHAPED).multiply(BACK!)
  curtain.matrixAutoUpdate = false
  curtain.matrixWorldNeedsUpdate = true
}
