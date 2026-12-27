import type { Cast } from "../sim/cast"
import { between, LID } from "../sim/pose"
import type { Pieces } from "./assets"
import { MIRROR_BALL } from "./moving"
import { openFor } from "./roomParts"

// What moves by itself in the Igloo, as in blender/rooms/igloo.py: its door, the door of the fridge, and the ball of mirrors.

/** A point in the tunnel right behind the door, from how near to that somebody has it wide open and from how far off it starts to open,
 * and how far it turns. It swings into the tunnel, so it has to be open before somebody there is within its reach. */
const IGLOO_DOOR = { x: -2.53, y: 0, z: -1.039 }
const OPENED = { near: 0.72, far: 1.11 }
const TURNS = { door: 1.5, fridge: 1.85 }

/** Moves the pieces of its model after so many seconds, for those who are in it. */
export function moveIgloo({ door, fridge, mirrorBall }: Pieces, time: number, all: Cast["all"]) {
  door!.rotation.y = openFor(all, IGLOO_DOOR, OPENED) * TURNS.door // out into the tunnel
  const hungry = all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith("fridge "))?.rest?.time ?? 0
  fridge!.rotation.y = -(between(hungry, LID.opens, LID.open) - between(hungry, LID.closes, LID.closed)) * TURNS.fridge
  mirrorBall!.rotation.y = time * MIRROR_BALL
}
