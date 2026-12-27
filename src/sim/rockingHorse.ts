import type { Walker } from "./cast"
import type { Point3 } from "./plan"
import { between } from "./pose"
import type { Activity } from "./rooms"

// The rocking horse of the Attic rolls to and fro on its runners, along with whoever rides it.

/** The rocking horse, as in blender/finds.py and blender/rooms/attic.py before the room is enlarged: which way it faces, how large the
 * circle is that its runners are a part of, and how far below the middle of that its rider sits. */
export const HORSE = { heading: (-62 * Math.PI) / 180, round: 0.8, below: 0.325 }
/** How far it tips either way, in radians, and how fast. */
const ROCKS = { far: 0.15, pace: 2.2 }

/** How far it is tipped forward after so many seconds of a ride that lasts so long. It begins and ends standing still. */
export const tippedAt = (time: number, lasts: number) =>
  (between(time, 0.6, 5) - between(time, lasts - 5, lasts - 0.6)) * ROCKS.far * Math.sin(time * ROCKS.pace)

/** Moves whoever rides it along with it. */
export function rock(spots: ReadonlyMap<Walker, Point3 & { activity: Activity; scale: number }>) {
  for (const [walker, { activity, scale, ...spot }] of spots) {
    if (activity !== "rockingHorse" || !walker.rest) continue
    const tipped = tippedAt(walker.rest.time, walker.rest.seconds)
    const [sin, cos] = [Math.sin(tipped), Math.cos(tipped)]
    const [round, down] = [HORSE.round * scale, HORSE.below * scale]
    const far = round * tipped - down * sin
    const [x, y, z] = [
      spot.x + Math.sin(HORSE.heading) * far,
      spot.y + down * (1 - cos),
      spot.z + Math.cos(HORSE.heading) * far,
    ]
    const normal = { x: Math.sin(HORSE.heading) * sin, y: cos, z: Math.cos(HORSE.heading) * sin }
    Object.assign(walker, { fromX: x, toX: x, fromY: y, toY: y, fromZ: z, toZ: z })
    Object.assign(walker, { fromNormal: normal, toNormal: normal })
  }
}
