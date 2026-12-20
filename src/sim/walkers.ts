/** A penguin strolling from tile to tile. Decoration only: nothing here touches coins or happiness. */
export interface Walker {
  /** The tile it is leaving. */
  fromX: number
  fromZ: number
  /** The tile it is walking to; the same one while it rests. */
  toX: number
  toZ: number
  /** How far it has walked, 0 to 1. A resting penguin starts below 0 and counts up, so lower means a longer rest. */
  progress: number
  /** Tiles per second. */
  readonly speed: number
}

/** How much penguins like to step on a tile. 0 means they can't. */
export type Appeal = (x: number, z: number) => number

const STEPS = [
  [1, 0],
  [0, 1],
  [-1, 0],
  [0, -1],
] as const
const REST_CHANCE = 0.12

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
      this.all[i] = { fromX: x, fromZ: z, toX: x, toZ: z, progress: -Math.random() * 2, speed }
    }
    this.all = this.all.slice(0, count).filter((walker) => !this.#isBuiltOver(walker))
  }

  advance(seconds: number) {
    for (const walker of this.all) {
      walker.progress += walker.speed * seconds
      if (walker.progress >= 1) this.#arrive(walker)
    }
  }

  /** Rests, or picks the next step: usually straight on or along a path, seldom back. */
  #arrive(walker: Walker) {
    const { toX: x, toZ: z } = walker
    const aheadX = x - walker.fromX
    const aheadZ = z - walker.fromZ
    walker.fromX = x
    walker.fromZ = z
    if (Math.random() < REST_CHANCE) {
      walker.progress = -Math.random() * 4
      return
    }
    walker.progress = 0
    let best = 0
    for (const [dx, dz] of STEPS) {
      if (this.#isTaken(x + dx, z + dz)) continue
      const turn = dx * aheadX + dz * aheadZ // 1 is straight on, -1 is back
      const wish = Math.random() * this.#appeal(x + dx, z + dz) * (turn > 0 ? 3 : turn < 0 ? 0.2 : 1)
      if (wish <= best) continue
      best = wish
      walker.toX = x + dx
      walker.toZ = z + dz
    }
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
