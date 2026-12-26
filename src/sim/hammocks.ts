import type { Walker } from "./cast"
import type { Point3 } from "./plan"
import { between } from "./pose"
import type { Activity } from "./rooms"

// The hammocks of the Surf Shop sway with whoever lies in them.

/** How high up they hang, as in blender/beach.py, before the room is enlarged. */
const HANGS = 0.5
/** How far they swing to either side, in radians, and how fast. */
const SWING = { far: 0.13, pace: 1.7 }

/** How far one is to the side after so many seconds of a rest that lasts so long. It begins and ends hanging still. */
export const swingAt = (time: number, lasts: number) =>
  (between(time, 0.4, 3) - between(time, lasts - 3, lasts - 0.4)) * SWING.far * Math.sin(time * SWING.pace)

/** Moves those who lie in one along with it. */
export function sway(spots: ReadonlyMap<Walker, Point3 & { activity: Activity; heading: number; scale: number }>) {
  for (const [walker, { activity, heading, scale, ...spot }] of spots) {
    if (activity !== "hammock" || !walker.rest) continue
    const angle = -swingAt(walker.rest.time, walker.rest.seconds) // seen from it, the cloth turns the other way
    const [sin, cos] = [Math.sin(angle), Math.cos(angle)]
    /** To its left. */
    const side = { x: Math.cos(heading), z: -Math.sin(heading) }
    const below = HANGS * scale - spot.y
    const [x, y, z] = [spot.x + side.x * sin * below, spot.y + (1 - cos) * below, spot.z + side.z * sin * below]
    const normal = { x: -side.x * sin, y: cos, z: -side.z * sin }
    Object.assign(walker, { fromX: x, toX: x, fromY: y, toY: y, fromZ: z, toZ: z })
    Object.assign(walker, { fromNormal: normal, toNormal: normal })
  }
}
