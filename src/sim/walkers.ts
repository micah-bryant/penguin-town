import type { Pose } from "./pose"

/** A penguin strolling from tile to tile. Decoration only: nothing here touches coins or happiness. */
export interface Walker {
  /** The tile it is leaving. */
  fromX: number
  fromZ: number
  /** The tile it is walking to; the same one while it rests. */
  toX: number
  toZ: number
  /** How far it has walked, 0 to 1. */
  progress: number
  /** The direction it faces. */
  heading: number
  /** What it stopped to do, if anything. */
  rest?: Rest | undefined
  /** Tiles per second. */
  readonly speed: number
  /** The pet it is taking for a walk, if any, which trots along behind. */
  readonly pet?: { x: number; z: number; heading: number } | undefined
}

interface Rest {
  pose: keyof typeof RESTS
  /** Seconds since it started. */
  time: number
  /** How far away the penguin is that it throws a snowball at. */
  distance: number
}

/** How much penguins like to step on a tile. 0 means they can't. */
export type Appeal = (x: number, z: number) => number

const STEPS = [
  [1, 0],
  [0, 1],
  [-1, 0],
  [0, -1],
] as const
/** One penguin in fifty has a pet with it. */
const PET_CHANCE = 1 / 50
/** How far behind a penguin its pet stays, in tiles. */
export const PET_DISTANCE = 0.36
const REST_CHANCE = 0.12
/** What penguins do when they stop, and for how many seconds. */
const RESTS = { stand: 3, wave: 2, sit: 8, dance: 8, throw: 2.5 } satisfies Partial<Record<Pose, number>>
/** The nearest and farthest that a snowball is thrown, in tiles. */
const THROW_REACH = [1.5, 6] as const

export class Walkers {
  all: Walker[] = []
  readonly #size: number
  readonly #appeal: Appeal

  /** `size` is how many tiles the map has along each side. */
  constructor(size: number, appeal: Appeal) {
    this.#size = size
    this.#appeal = appeal
  }

  /** Call when the island has changed: sets how many there should be, and moves any that were built over. */
  settle(count: number) {
    const free = this.#freeTiles()
    // The others keep their place in the list, because it decides their color.
    for (let i = 0; i < count && free.length > 0; i++) {
      if (this.all[i] && !this.#isBuiltOver(this.all[i]!)) continue
      const [[x, z]] = free.splice(Math.floor(Math.random() * free.length), 1) as [[number, number]]
      const speed = 0.6 + Math.random() * 0.5
      const heading = Math.random() * Math.PI * 2
      const rest: Rest = { pose: "stand", time: Math.random() * RESTS.stand, distance: 0 }
      const behind = { x: x - Math.sin(heading) * PET_DISTANCE, z: z - Math.cos(heading) * PET_DISTANCE, heading }
      const pet = Math.random() < PET_CHANCE ? behind : undefined
      this.all[i] = { fromX: x, fromZ: z, toX: x, toZ: z, progress: 0, heading, rest, speed, pet }
    }
    this.all = this.all.slice(0, count).filter((walker) => !this.#isBuiltOver(walker))
  }

  advance(seconds: number) {
    for (const walker of this.all) {
      if (walker.rest) {
        walker.rest.time += seconds
        if (walker.rest.time >= RESTS[walker.rest.pose]) walker.rest = undefined
        continue
      }
      walker.progress += walker.speed * seconds
      if (walker.progress >= 1) this.#arrive(walker)
      this.#bringPet(walker)
    }
  }

  /** Pulls the pet along as if on a leash, so it cuts corners instead of turning on the spot. */
  #bringPet({ pet, fromX, fromZ, toX, toZ, progress }: Walker) {
    if (!pet) return
    const dx = fromX + (toX - fromX) * progress - pet.x
    const dz = fromZ + (toZ - fromZ) * progress - pet.z
    const distance = Math.hypot(dx, dz)
    if (distance <= PET_DISTANCE) return
    const share = 1 - PET_DISTANCE / distance
    pet.x += dx * share
    pet.z += dz * share
    pet.heading = Math.atan2(dx, dz)
  }

  /** Rests, or picks the next step: usually straight on or along a path, seldom back. */
  #arrive(walker: Walker) {
    const { toX: x, toZ: z } = walker
    const aheadX = x - walker.fromX
    const aheadZ = z - walker.fromZ
    walker.fromX = x
    walker.fromZ = z
    walker.progress = 0
    if (Math.random() < REST_CHANCE) return this.#rest(walker)
    let best = 0
    for (const [dx, dz] of STEPS) {
      if (this.#isTaken(x + dx, z + dz)) continue
      const turn = dx * aheadX + dz * aheadZ // 1 is straight on, -1 is back
      const wish = Math.random() * this.#appeal(x + dx, z + dz) * (turn > 0 ? 3 : turn < 0 ? 0.2 : 1)
      if (wish <= best) continue
      best = wish
      walker.toX = x + dx
      walker.toZ = z + dz
      walker.heading = Math.atan2(dx, dz)
    }
  }

  /** Stops to do something. A snowball needs another penguin to throw it at. */
  #rest(walker: Walker) {
    const poses = Object.keys(RESTS) as (keyof typeof RESTS)[]
    const pose = poses[Math.floor(Math.random() * poses.length)]!
    walker.rest = { pose, time: 0, distance: 0 }
    if (pose !== "throw") return
    const [near, far] = THROW_REACH
    for (const other of this.all) {
      const dx = other.toX - walker.toX
      const dz = other.toZ - walker.toZ
      const distance = Math.hypot(dx, dz)
      if (distance < near || distance > far) continue
      walker.heading = Math.atan2(dx, dz)
      walker.rest.distance = distance
      return
    }
    walker.rest.pose = "wave"
  }

  #isTaken(x: number, z: number): boolean {
    return this.all.some((other) => other.toX === x && other.toZ === z)
  }

  #isBuiltOver({ fromX, fromZ, toX, toZ }: Walker): boolean {
    return this.#appeal(fromX, fromZ) === 0 || this.#appeal(toX, toZ) === 0
  }

  #freeTiles(): [x: number, z: number][] {
    const tiles = Array.from({ length: this.#size ** 2 }, (_, i): [number, number] => [
      i % this.#size,
      Math.floor(i / this.#size),
    ])
    return tiles.filter(([x, z]) => this.#appeal(x, z) > 0 && !this.#isTaken(x, z))
  }
}
