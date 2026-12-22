import type { Point3 } from "./plan"

/** A point on a pet's way. It hops there, or slides there so many tiles a second. */
export interface PetStop extends Point3 {
  slide?: number | undefined
}

/** A pet's own place at the Pet Park, and which way it faces there. */
export interface PetHome extends Point3 {
  heading: number
}

/** A pet out with a penguin, or one of those that live at the Pet Park. It never leaps: it goes everywhere itself. */
export interface Pet extends Point3 {
  heading: number
  /** Which of the colors it has: a number below PET_COLORS. */
  readonly color: number
  /** Hops made so far. It is in the air in between whole numbers. */
  hops: number
  /** Where it goes next, in order. */
  route: PetStop[]
  /** Where it lives, unless it is a penguin's own. */
  readonly home?: PetHome | undefined
}

/** Tiles per second. Penguins walk more slowly, so a pet that is left behind catches up. */
const SPEED = 2.2
/** How quickly it turns, in radians per second. */
const TURN_SPEED = 9
const HOPS_PER_TILE = 3
const HOPS_PER_SECOND = 2.2
/** How many times a second, by chance, a pet waiting at home gives a hop. */
const HOP_CHANCE = 0.3

/** How many colors of pets there are. */
export const PET_COLORS = 9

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
      if (stop.x !== pet.x || stop.z !== pet.z) turnPet(pet, Math.atan2(stop.x - pet.x, stop.z - pet.z), seconds)
      const share = move / toStop
      pet.x += (stop.x - pet.x) * share
      pet.y += (stop.y - pet.y) * share
      pet.z += (stop.z - pet.z) * share
      if (stop.slide === undefined) pet.hops += move * HOPS_PER_TILE
      else land(pet, move / speed)
    }
    time -= move / speed
    left -= move
    if (move < toStop || pet.route.length === 0) break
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

/** What a pet that lives at the Pet Park does while no penguin is out with it: goes home, and waits there. */
export function waitAtHome(pet: Pet, seconds: number) {
  if (movePet(pet, seconds)) return
  turnPet(pet, pet.home!.heading, seconds)
  if (Math.random() < HOP_CHANCE * seconds) hop(pet, seconds)
  else land(pet, seconds)
}
