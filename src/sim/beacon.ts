import { currentStep, type Walker } from "./cast"
import type { Point3 } from "./plan"
import { between, FLIGHT } from "./pose"
import type { Activity } from "./rooms"

// A flight round the Beacon. One steps back against the jet pack in its station, walks out onto the pad with it, takes off, goes
// once round the tower, lands, and hangs the pack back up. The plate it stands on tips up for that. Those at the railing turn to
// look, and wave.

/** Places as in blender/rooms/beacon.py, before the room is enlarged: the middle of the launch pad, where one stands to
 * put on the pack that hangs right behind, and the middle of the tower. */
export const LAUNCH_PAD = { x: 2.82, y: 0.08, z: 0.15 }
export const PACK_STATION = { x: LAUNCH_PAD.x, y: LAUNCH_PAD.y, z: -0.485 }
/** How far the plate goes from its middle to its right edge, where it turns, and how far it tips up, in radians. */
export const PLATE = { half: 0.518, tips: 0.4 }
/** Before the hatch to the switch of the light, where that swings up clear of whoever comes: the way "switch" in the script. */
export const HATCH = { x: -2.15, z: 0.97 }
const TOWER = { x: -0.6, z: -0.58 }
/** How high it goes, and how much higher and lower on the way. */
const [HIGH, WAVES] = [1.75, 0.16]
/** How far it leans forward at its fastest, in radians. */
const LEANS = 0.5
/** From how near those at the railing wave, in tiles. */
const NEARBY = 5

/** Its way round the tower: how far that is from the middle of it to the right, where the pad is, to the left, to the front and to the
 * back, nearer where it would be out of the picture. */
const ROUND = { right: 3.51, left: 2.95, front: 3.3, back: 2.5 }
const START = Math.asin((LAUNCH_PAD.z - TOWER.z) / ROUND.front)

/** How far the plate is tipped up after so many seconds of a flight, in radians. */
export const plateAt = (time: number) =>
  (between(time, FLIGHT.tips, FLIGHT.tipped) - between(time, FLIGHT.levels, FLIGHT.level)) * PLATE.tips

/** Where the middle of the plate is when it is tipped up so far, before the room is enlarged. */
export const plateMiddle = (tipped: number): Point3 => ({
  x: LAUNCH_PAD.x + PLATE.half * (1 - Math.cos(tipped)),
  y: LAUNCH_PAD.y + PLATE.half * Math.sin(tipped),
  z: LAUNCH_PAD.z,
})

/** Where whoever flies is after so many seconds, before the room is enlarged, which way it faces, and how fast it is, 0 to 1. */
export function flightAt(time: number): Point3 & { heading: number; speed: number; tipped: number } {
  const { goes, there, lifts, up, arrives, lands, returns, back } = FLIGHT
  const out = between(time, goes, there) - between(time, returns, back)
  const risen = between(time, lifts, up) - between(time, arrives, lands)
  // It is on its way round before it is all the way up, and until it begins to come down.
  const [from, to] = [up - 0.4, arrives + 0.4]
  const angle = START + between(time, from, to) * Math.PI * 2
  const speed = between(time, from, from + 2.5) - between(time, to - 2.5, to)
  const isOnPad = time < from || time > to
  // It stands square on the plate until it lifts off, and is upright again soon after.
  const tipped = time < up ? plateAt(time) * (1 - between(time, lifts, from)) : 0
  const plate = plateMiddle(tipped)
  return {
    x: isOnPad ? plate.x : TOWER.x + Math.cos(angle) * (Math.cos(angle) > 0 ? ROUND.right : ROUND.left),
    y: plate.y + risen * (HIGH + Math.sin(time * 1.1) * WAVES * speed),
    z: isOnPad
      ? PACK_STATION.z + (LAUNCH_PAD.z - PACK_STATION.z) * out
      : TOWER.z + Math.sin(angle) * (Math.sin(angle) > 0 ? ROUND.front : ROUND.back),
    heading: isOnPad ? 0 : -angle * speed + (time > (from + to) / 2 ? (speed - 1) * Math.PI * 2 : 0),
    speed,
    tipped,
  }
}

/** Has the light on in the first picture, which is the only one with less motion: whoever is at the switch has only just come. */
export function openBeacon(spots: ReadonlyMap<Walker, { activity: Activity }>) {
  for (const [{ rest }, { activity }] of spots) if (rest && activity === "switch") rest.time = 0
}

/** Moves whoever flies, and has those at the railing look and wave. */
export function fly(spots: ReadonlyMap<Walker, { activity: Activity; heading: number; scale: number }>) {
  const [flyer, spot] = [...spots].find(([{ rest }, { activity }]) => activity === "fly" && rest) ?? []
  if (!flyer || !spot) return
  const { time } = flyer.rest!
  const { worn, goes, there, lifts, lands, returns, back, hangs } = FLIGHT
  const { heading, speed, tipped, ...at } = flightAt(time)
  const [x, y, z] = [at.x * spot.scale, at.y * spot.scale, at.z * spot.scale]
  const lean = Math.sin(speed * LEANS)
  const normal = tipped
    ? { x: Math.sin(tipped), y: Math.cos(tipped), z: 0 }
    : { x: Math.sin(heading) * lean, y: Math.cos(speed * LEANS), z: Math.cos(heading) * lean }
  Object.assign(flyer, { fromX: x, toX: x, fromY: y, toY: y, fromZ: z, toZ: z, heading })
  Object.assign(flyer, { fromNormal: normal, toNormal: normal })
  const isWalking = (time > goes && time < there) || (time > returns && time < back)
  const isFlying = time > lifts && time < lands
  flyer.rest!.pose = isFlying ? "fly" : isWalking ? "walk" : "stand"
  currentStep(flyer)!.gear = time > worn && time < hangs ? "jetpack" : undefined

  for (const [walker, { activity, heading: ownWay }] of spots) {
    if (activity !== "lookout" || !walker.rest) continue
    const [toX, toZ] = [x - walker.toX, z - walker.toZ]
    walker.heading = isFlying ? Math.atan2(toX, toZ) : ownWay
    walker.rest.pose = isFlying && Math.hypot(toX, toZ) < NEARBY ? "wave" : "stand"
  }
}
