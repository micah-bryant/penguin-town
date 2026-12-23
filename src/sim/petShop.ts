import { ahead, type Cast, currentStep, PET_DISTANCE, pick, type Walker } from "./cast"
import { type Pet, PET_COLORS, petAt, type PetHome } from "./pets"
import type { Point3 } from "./plan"
import type { Activity } from "./rooms"
import { type Floor, wayThrough } from "./ways"

/** How long whoever buys a pet has asked for one before it comes, and is glad to have it, in seconds. */
const [ASKS, GLAD] = [3, 2.5]
/** How long the place of a pet that was sold stays empty, in seconds, at least and at most. */
const [SOON, LATE] = [20, 40]
/** How near to somebody a pet can pass. */
const NEAR = 0.27
/** How long after each other two come in at least, in seconds. */
const APART = 2
/** How far to the right of the aisle a pet goes. */
const RIGHT = 0.16

/** Everybody in a room, and the pets that live there. */
export type Crowd = Pick<Cast, "all" | "residents">

/** Whether a pet that comes to live there is still on its way in from the door, by more than one point. */
export const isMovingIn = ({ route }: Pet) => route.length > 1

/** Whether nobody stays where a pet wants to go, neither a penguin nor another pet. */
export function isClear({ all, residents }: Crowd, pet: Pet, way: readonly Point3[]): boolean {
  const still: Point3[] = [...residents.values()].filter((other) => other !== pet && other.route.length === 0)
  for (const walker of all)
    if (walker.rest && !currentStep(walker)?.stay?.hidden) still.push({ x: walker.toX, y: walker.toY, z: walker.toZ })
  return way.every((to, i) => still.every((place) => distanceTo(place, way[i - 1] ?? pet, to) > NEAR))
}

/** How far a place is from the straight way between two others. */
function distanceTo({ x, y, z }: Point3, from: Point3, to: Point3): number {
  const [dx, dy, dz] = [to.x - from.x, to.y - from.y, to.z - from.z]
  const along = ((x - from.x) * dx + (y - from.y) * dy + (z - from.z) * dz) / (dx * dx + dy * dy + dz * dz || 1)
  const share = Math.min(1, Math.max(0, along))
  return Math.hypot(from.x + dx * share - x, from.y + dy * share - y, from.z + dz * share - z)
}

/** A way so far to the right that a pet and a penguin who come toward each other pass. */
export const keepingRight = (from: Point3, way: readonly Point3[]): Point3[] =>
  way.map(({ x, y, z }, i) => {
    const [before, after] = [way[i - 1] ?? from, way[i + 1] ?? { x, z }]
    const heading = Math.atan2(after.x - before.x, after.z - before.z)
    return { x: x - Math.cos(heading) * RIGHT, y, z: z + Math.sin(heading) * RIGHT }
  })

/** Sells the pets of a shop, to one guest at a time. The place of each is empty for a while, until another one comes. */
export class PetShop {
  readonly #plan: Floor & { pets: readonly PetHome[] }
  /** When another pet comes to each empty place. */
  readonly #empty = new Map<string, number>()

  constructor(plan: Floor & { pets: readonly PetHome[] }) {
    this.#plan = plan
  }

  advance(clock: number, spots: ReadonlyMap<Walker, Point3 & { activity: Activity }>, crowd: Crowd) {
    this.#restock(clock, crowd)
    const busy = [...spots].filter(([{ rest }]) => rest)
    const keeper = busy.find(([, { activity }]) => activity === "staff")?.[0]
    const buyers = busy.flatMap(([walker, { activity }]) => (activity === "order" ? [walker] : []))
    let served = buyers.find(({ pet }) => pet)
    if (served) {
      const { rest, pet } = served
      if (rest!.pose === "stand" && pet!.route.length === 0)
        Object.assign(rest!, { pose: "pet", seconds: rest!.time + GLAD })
    } else {
      const next = buyers.toSorted((a, b) => b.rest!.time - a.rest!.time)[0]
      if (keeper?.rest!.seconds === Infinity && next && next.rest!.time > ASKS && this.#sell(next, clock, crowd))
        served = next
    }
    if (keeper?.rest!.seconds === Infinity) keeper.rest!.pose = served ? "wave" : "stand"
  }

  /** One of the pets for sale that nobody is in the way of comes to the side of whoever buys it. */
  #sell(buyer: Walker, clock: number, crowd: Crowd): boolean {
    const wanted = new Set(crowd.all.map(({ outing }) => outing?.hangout.pet?.key))
    const at = { x: buyer.toX, y: buyer.toY, z: buyer.toZ }
    const beside = ahead(at, buyer.heading - Math.PI / 2, PET_DISTANCE)
    const free = [...crowd.residents].flatMap(([key, pet]) => {
      if (!pet.home!.isForSale || wanted.has(key) || pet.playing !== undefined || isMovingIn(pet)) return []
      const route = [...keepingRight(pet, wayThrough(this.#plan, pet, at)), beside]
      return isClear(crowd, pet, route) ? [{ key, pet, route }] : []
    })
    if (free.length === 0) return false
    const { key, pet, route } = pick(free)
    crowd.residents.delete(key)
    this.#empty.set(key, clock + SOON + Math.random() * (LATE - SOON))
    buyer.pet = { ...pet, home: undefined, route }
    buyer.rest!.time = 0
    Object.assign(currentStep(buyer)!.stay!, { bubble: "❤️", pet: [] })
    return true
  }

  /** Has other pets come in by the door to where one has been missing for long enough. */
  #restock(clock: number, crowd: Crowd) {
    for (const [key, when] of this.#empty) {
      if (clock < when) continue
      const home = this.#plan.pets[Number(key.split(" ")[1])]!
      const door = this.#plan.aisle[0]!
      const pet = petAt({ ...door, heading: 0 }, Math.floor(Math.random() * PET_COLORS), home)
      const route = [...keepingRight(door, wayThrough(this.#plan, door, home)), home]
      if (!isClear(crowd, pet, route)) continue
      pet.route = route
      crowd.residents.set(key, pet)
      this.#empty.delete(key)
      for (const [other, at] of this.#empty) this.#empty.set(other, Math.max(at, clock + APART))
    }
  }
}
