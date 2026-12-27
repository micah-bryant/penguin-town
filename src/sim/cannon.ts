import type { Point3 } from "./plan"
import type { Pet } from "./pets"
import { between } from "./pose"
import type { Activity } from "./rooms"
import type { Walker } from "./cast"

// The cannon of the Rooftop. A red pet hops into it and looks out over its rim, a puff of smoke, and it flies up to the cloud in a high
// bow. It comes back down the rainbow. All of it goes by the clock alone. Those who watch turn to look, and wave.

/** Places as in blender/rooms/rooftop.py, before the room is enlarged: the middle of the cannon and how high up its mouth is, how far down
 * in it the pet waits, and the cloud. */
export const CANNON = { x: 2.7, y: 0.75, z: -0.45, inside: 0.6 }
const CLOUD: Point3 = { x: 1.9, y: 1.3, z: -2.98 }
/** The middle of the rainbow, down which it slides. */
const RAINBOW: readonly Point3[] = [
  { x: 1.9, y: 1.35, z: -2.8 },
  { x: 1.95, y: 1.05, z: -2.35 },
  { x: 2.03, y: 0.85, z: -1.98 },
  { x: 2.12, y: 0.77, z: -1.66 },
]

/** One round, in seconds: when it hops in, is down in the cannon, looks out, ducks, is fired, is in the cloud, comes out again, leaves the
 * end of the rainbow, and lands where it lives. */
export const SHOT = {
  hops: 68,
  in: 69,
  peeks: 70.2,
  ducks: 79,
  fires: 80.4,
  there: 83,
  out: 85,
  leaves: 88,
  lands: 89.4,
  lasts: 100,
}
/** Where in a round a visit starts: it looks out already, and is fired soon after. */
const STARTS = 73
/** How high the bows go in which it hops in, flies up and sails back down, over the straight line. */
const [HOP, FLIGHT, SAILS] = [0.6, 0.45, 0.3]

/** How far it comes up there to look out, and goes down to duck. */
const [PEEKS, DUCKS] = [0.11, 0.1]

/** The second of the round that it is. */
export const shotAt = (clock: number) => (clock + STARTS) % SHOT.lasts

const mix = (a: Point3, b: Point3, t: number, bow = 0): Point3 => ({
  x: a.x + (b.x - a.x) * t,
  y: a.y + (b.y - a.y) * t + 4 * bow * t * (1 - t),
  z: a.z + (b.z - a.z) * t,
})
/** How far along it is from one moment to another, 0 to 1. */
const along = (t: number, from: number, to: number) => Math.min(1, Math.max(0, (t - from) / (to - from)))

/** Where the pet is at a second of the round, before the room is enlarged, and which way it looks. */
export function petInRound(t: number, home: Point3 & { heading: number }): Point3 & { heading: number } {
  const down = { ...CANNON, y: CANNON.inside }
  const { heading } = home
  if (t < SHOT.hops || t >= SHOT.lands) return { x: home.x, y: home.y, z: home.z, heading }
  if (t < SHOT.in) {
    // Up first, clear of the belly of the cannon.
    const [up, over] = [along(t, SHOT.hops, SHOT.in), along(t, SHOT.hops, SHOT.in) ** 1.8]
    return { ...mix(home, down, over), y: mix(home, down, up, HOP).y, heading: heading * (1 - up) }
  }
  if (t < SHOT.fires) {
    const looks = between(t, SHOT.peeks, SHOT.peeks + 0.8) - between(t, SHOT.ducks, SHOT.ducks + 0.5)
    // To its left, to its right, and to the front again.
    const turned = Math.sin(((t - SHOT.peeks) / (SHOT.ducks - SHOT.peeks)) * Math.PI * 2) * 0.7 * looks
    return {
      ...down,
      y: CANNON.inside + looks * PEEKS - (1 - looks) * DUCKS * between(t, SHOT.in, SHOT.in + 0.3),
      heading: turned,
    }
  }
  if (t < SHOT.there) {
    // Straight up until it is out.
    const from = { ...down, y: CANNON.y }
    const [out, far] = [along(t, SHOT.fires, SHOT.fires + 0.15), along(t, SHOT.fires + 0.15, SHOT.there)]
    if (out < 1) return { ...mix({ ...down, y: down.y - DUCKS }, from, out), heading: 0 }
    // It turns its back to those who look, as it flies away from them.
    return { ...mix(from, CLOUD, 1 - (1 - far) ** 1.35, FLIGHT), heading: between(far, 0, 0.4) * (Math.PI + 0.3) }
  }
  if (t < SHOT.out) return { ...CLOUD, heading: 0 }
  if (t < SHOT.leaves) {
    const slid = along(t, SHOT.out, SHOT.leaves) ** 1.4 * RAINBOW.length
    const stops = [CLOUD, ...RAINBOW]
    const k = Math.min(RAINBOW.length - 1, Math.floor(slid))
    return { ...mix(stops[k]!, stops[k + 1]!, slid - k), heading: 0.15 }
  }
  const sailed = along(t, SHOT.leaves, SHOT.lands)
  const at = mix(RAINBOW.at(-1)!, home, sailed, SAILS)
  // In a bow round the belly of the cannon.
  return { ...at, x: at.x - 0.4 * sailed * (1 - sailed), heading: 0.15 + (heading - 0.15) * sailed }
}

/** Moves the pet, and has those who watch look at it and wave once it is up in the air. */
export function shoot(
  clock: number,
  residents: Iterable<Pet>,
  spots: ReadonlyMap<Walker, { activity: Activity; heading: number; scale: number }>,
) {
  const pet = [...residents].find(({ home }) => home?.flies)
  if (!pet) return
  const t = shotAt(clock)
  const scale = pet.home!.flies!
  const home = { ...pet.home!, x: pet.home!.x / scale, y: pet.home!.y / scale, z: pet.home!.z / scale }
  const at = petInRound(t, home)
  Object.assign(pet, { x: at.x * scale, y: at.y * scale, z: at.z * scale, heading: at.heading })
  // At home it hops twice now and then.
  pet.hops = t < SHOT.hops || t > SHOT.lands ? 2 * along((t + 2) % 9, 0, 1) : 0
  const isBusy = t > SHOT.hops && t < SHOT.lands + 1
  const isUp = t > SHOT.fires && t < SHOT.lands
  for (const [walker, { activity, heading }] of spots) {
    if (activity !== "lookout" || !walker.rest) continue
    walker.heading = isBusy ? Math.atan2(pet.x - walker.toX, pet.z - walker.toZ) : heading
    walker.rest.pose = isUp ? "wave" : "stand"
    // Nobody leaves in the middle of a round.
    if (isBusy) walker.rest.seconds = Math.max(walker.rest.seconds, walker.rest.time + SHOT.lands + 1 - t)
  }
}
