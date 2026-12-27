import type { Walker } from "./cast"
import type { Point3 } from "./plan"
import { between } from "./pose"
import type { Activity } from "./rooms"

// The cart of the Mine Shack. A guest hops in, it rolls into the mountain, and comes back out a while later.

/** Its way as in blender/rooms/mineShack.py, before the room is enlarged: where it stands, and how its rails bend into the mountain. */
const [START, BEND, END] = [
  { x: 1.55, z: -0.65 },
  { x: 3.2, z: -2.2 },
  { x: 1.5, z: -3.7 },
]
/** When it leaves, is deep in the mountain, starts back and stands again, and how long all that takes, in seconds. */
export const CART = { leaves: 1.2, inside: 6.2, returns: 9.2, stops: 14.2, lasts: 15.2 }

/** Where the cart is after so many seconds of a ride, before the room is enlarged, and which way it is turned. */
export function cartAt(time: number): { x: number; z: number; heading: number } {
  const t = between(time, CART.leaves, CART.inside) - between(time, CART.returns, CART.stops)
  const on = (axis: "x" | "z") => (1 - t) ** 2 * START[axis] + 2 * t * (1 - t) * BEND[axis] + t * t * END[axis]
  const back = (axis: "x" | "z") => (1 - t) * (START[axis] - BEND[axis]) + t * (BEND[axis] - END[axis])
  return { x: on("x"), z: on("z"), heading: Math.atan2(back("x"), back("z")) }
}

/** Takes whoever sits in the cart along. */
export function rideCart(spots: ReadonlyMap<Walker, Point3 & { activity: Activity; scale: number }>) {
  for (const [walker, spot] of spots) {
    if (spot.activity !== "cartRide" || !walker.rest) continue
    const [now, start] = [cartAt(walker.rest.time), cartAt(0)]
    const [x, z] = [spot.x + (now.x - start.x) * spot.scale, spot.z + (now.z - start.z) * spot.scale]
    Object.assign(walker, { fromX: x, toX: x, fromZ: z, toZ: z, heading: now.heading })
  }
}
