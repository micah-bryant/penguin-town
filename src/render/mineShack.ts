import type { Cast } from "../sim/cast"
import { cartAt } from "../sim/mineCart"
import type { Pieces } from "./assets"
import { ENLARGED } from "./roomParts"

/** Rolls the cart along with whoever sits in it. It shakes a little on its rails. */
export function moveMineShack({ cart }: Pieces, all: Cast["all"]) {
  const rider = all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith("cartRide "))
  const { x, z, heading } = cartAt(rider?.rest!.time ?? 0)
  cart!.position.set(x * ENLARGED, 0, z * ENLARGED)
  cart!.rotation.set(0, heading, Math.sin((x + z) * 40) * 0.012 * Math.min(1, Math.abs(z + 0.65) * 4))
}
