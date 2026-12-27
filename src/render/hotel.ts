import type { Cast } from "../sim/cast"
import type { Pieces } from "./assets"
import { slideLift } from "./goldenLift"
import { openFor } from "./roomParts"

// The doors of the Hotel, as in blender/rooms/hotel.py: the two leaves of the front door, and those of the lift.

/** Where the front door is, and from how near it is wide open. It stays shut for whoever only checks in. */
const FRONT = { x: 0, y: 0, z: -2.2 }
const PUSHED = { near: 0.7, far: 1.15 }
/** How far each leaf turns, out of the room. */
const TURNS = 1.45
/** Before the lift, how its leaves slide, and from how near the bellhop has it open and starts to open it, in tiles. */
const LIFT = { x: -2.3, y: 0, z: -0.38, turn: 90, near: 0.3, far: 1 }

/** The front door swings open for whoever comes or goes, and the lift for the bellhop, also while that loads luggage. */
export function moveHotel(pieces: Pieces, all: Cast["all"]) {
  const open = openFor(all, FRONT, PUSHED) * TURNS
  pieces["doorLeft"]!.rotation.y = open
  pieces["doorRight"]!.rotation.y = -open
  const bellhop = all.find(({ outing }) => outing?.hangout.key.startsWith("bellhop"))!
  slideLift(pieces, LIFT, openFor([{ ...bellhop, rest: undefined }], LIFT, LIFT))
}
