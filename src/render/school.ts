import type { Cast } from "../sim/cast"
import type { Pieces } from "./assets"
import { openFor } from "./roomParts"

// What moves by itself in the School, as in blender/rooms/school.py: the door on the left, and the fan over the class.

/** The middle of the foot of the door, from how near somebody has it wide open and from how far off it starts to open, and how far it
 * turns. */
const SCHOOL_DOOR = { x: -3.2, y: 0.1, z: 1.42 }
const OPENED = { near: 0.75, far: 1.2 }
const TURNS = 1.75
/** How far the fan turns in a second: slowly, as nobody is to look at it for long. */
const FAN = 0.9

/** Moves the pieces of its model after so many seconds, for those who are in it. */
export function moveSchool({ door, fan }: Pieces, time: number, all: Cast["all"]) {
  // Its hinge is toward the viewer, and it swings out of the room.
  door!.rotation.y = openFor(all, SCHOOL_DOOR, OPENED) * TURNS
  fan!.rotation.y = time * FAN
}
