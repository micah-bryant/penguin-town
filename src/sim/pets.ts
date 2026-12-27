import type { Point3 } from "./plan"

/** A point on a pet's way. It hops there, or slides there so many tiles a second. */
export interface PetStop extends Point3 {
  slide?: number | undefined
}

/** A pet's own place, and which way it faces there. */
export interface PetHome extends Point3 {
  heading: number
  /** How far from there it wanders about, if it does. */
  roams?: number | undefined
  /** A round that it goes on now and then, back to its place in the end. */
  round?: readonly PetStop[] | undefined
  /** The color of one that bounces there all the time, if it does. */
  bounces?: number | undefined
  /** How much its room is enlarged, for a red one that is fired out of a cannon there: see cannon.ts. */
  flies?: number | undefined
  /** Whether the one that lives there is for sale. */
  isForSale?: true | undefined
}

/** A pet out with a penguin, or one that lives at a place. It never leaps: it goes everywhere itself. */
export interface Pet extends Point3 {
  heading: number
  /** Which of the colors it has: a number below PET_COLORS. */
  readonly color: number
  /** Hops made so far. It is in the air in between whole numbers. */
  hops: number
  /** Where it goes next, in order. */
  route: PetStop[]
  /** For how many seconds it has been playing with its own toy, while it does. */
  playing?: number | undefined
  /** Whether it has a ball that it brings back. */
  carries?: true | undefined
  /** Where it lives, unless it is a penguin's own. */
  readonly home?: PetHome | undefined
}

/** Tiles per second. Penguins walk more slowly, so a pet that is left behind catches up. */
const SPEED = 2.2
/** How quickly it turns, in radians per second. */
const TURN_SPEED = 9
/** How much a pet in a tube looks toward the viewer. With 1 it is halfway when it runs sideways. */
const LOOKS_OUT = 0.7
const HOPS_PER_TILE = 3
const HOPS_PER_SECOND = 2.2
/** How many times a second, by chance, a pet waiting at home gives a hop. */
const HOP_CHANCE = 0.3
/** And how many times a second it sets off to somewhere near its home, or on its round. */
const ROAM_CHANCE = 0.2
const ROUND_CHANCE = 0.07

/** How many times a second a pet on a play floor gets out its toy, if there is room, and for how long it plays. */
export const TRICK_CHANCE = 0.1
export const TRICK_SECONDS = 9

/** How far pets on a play floor wander from their own place there, and how many tiles a second they race. */
export const PLAY_FLOOR = 1.05
export const RACING = 3.2

/** How many colors of pets there are. */
export const PET_COLORS = 10
export const RED = 1
export const GREEN = 2

export const petAt = ({ x, y, z, heading }: PetHome, color: number, home?: PetHome): Pet => ({
  x,
  y,
  z,
  heading,
  color,
  hops: 0,
  route: [],
  home,
})

const distance = (a: Point3, b: Point3) => Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z)

/**
 * Moves a pet along its route, and then on to `goal` if there is one, but no nearer to that than `short`, measured
 * along the way. Returns whether it moved.
 */
export function movePet(pet: Pet, seconds: number, goal?: PetStop, short = 0): boolean {
  let left = -short
  let last: Point3 = pet
  for (const stop of goal ? [...pet.route, goal] : pet.route) {
    left += distance(last, stop)
    last = stop
  }
  if (left < 1e-6) return false // no more than rounding leaves over
  for (let time = seconds; time > 0 && left > 0;) {
    const stop = pet.route[0] ?? goal
    if (!stop) break
    const toStop = distance(pet, stop)
    const speed = stop.slide ?? SPEED
    const move = Math.min(toStop, left, speed * time)
    if (move > 0) {
      // One that races through a tube looks partly toward the viewer, who would otherwise see it only from the side.
      const front = pet.home?.round && stop.slide ? LOOKS_OUT * Math.hypot(stop.x - pet.x, stop.z - pet.z) : 0
      if (stop.x !== pet.x || stop.z !== pet.z)
        turnPet(pet, Math.atan2(stop.x - pet.x, stop.z - pet.z + front), seconds)
      const share = move / toStop
      pet.x += (stop.x - pet.x) * share
      pet.y += (stop.y - pet.y) * share
      pet.z += (stop.z - pet.z) * share
      if (stop.slide === undefined) pet.hops += move * HOPS_PER_TILE
      else land(pet, move / speed)
    }
    time -= move / speed
    left -= move
    if (toStop - move > 1e-6 || pet.route.length === 0) break
    pet.route.shift()
  }
  return true
}

/** Turns a pet toward a heading. */
export function turnPet(pet: Pet, heading: number, seconds: number) {
  const gap = Math.atan2(Math.sin(heading - pet.heading), Math.cos(heading - pet.heading))
  pet.heading += Math.sign(gap) * Math.min(Math.abs(gap), TURN_SPEED * seconds)
}

/** Hops on the spot. */
export function hop(pet: Pet, seconds: number) {
  pet.hops += seconds * HOPS_PER_SECOND
}

/** Comes down from the hop it is in, if any. */
export function land(pet: Pet, seconds: number) {
  pet.hops = Math.min(Math.ceil(pet.hops), pet.hops + seconds * HOPS_PER_SECOND)
}

/** Goes on playing with its toy until it is done with that, if it is at it. Returns whether it was. */
export function playOn(pet: Pet, seconds: number): boolean {
  if (pet.playing === undefined) return false
  pet.playing += seconds
  if (pet.playing >= TRICK_SECONDS) pet.playing = undefined
  return true
}

/** What a pet does while no penguin is out with it: goes home and waits there, wanders about near it, or plays. */
export function waitAtHome(pet: Pet, seconds: number) {
  if (pet.home!.flies || playOn(pet, seconds)) return
  if (movePet(pet, seconds)) return
  const { x, y, z, heading, roams, round, bounces } = pet.home!
  if (bounces !== undefined) return hop(pet, seconds)
  if (roams && Math.random() < ROAM_CHANCE * seconds) {
    const [angle, far] = [Math.random() * Math.PI * 2, Math.sqrt(Math.random()) * roams]
    pet.route = [{ x: x + Math.cos(angle) * far, y, z: z + Math.sin(angle) * far }]
    return
  }
  if (round && Math.random() < ROUND_CHANCE * seconds) {
    pet.route = [...round, { x, y, z }]
    return
  }
  if (!roams) turnPet(pet, heading, seconds) // else it stays as it came
  if (Math.random() < HOP_CHANCE * seconds) hop(pet, seconds)
  else land(pet, seconds)
}
