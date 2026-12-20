import type { ArcadeGame, Key } from "./arcade"

// Like the original's Bean Counters: catch the bags of coffee a truck throws, and carry them to the platform.

export const WIDTH = 100
export const HEIGHT = 75

/** The penguin walks between the platform and the truck. */
export const PLATFORM_EDGE = 14
export const TRUCK_EDGE = 86
/** Where the penguin's flippers are, which is where things are caught. */
export const CATCH_HEIGHT = 50
export const LEVELS = 5
/** More than this many bags at once, and the penguin falls under them. */
export const MOST_BAGS = 5
const START_LIVES = 3
const BAG_POINTS = 10
/** Units per second, with nothing to carry. Each bag makes the penguin slower. */
const WALK_SPEED = 55
const SLOWER_PER_BAG = 0.08
/** How far from the penguin's middle something can be caught. */
const REACH = 6
/** Where things leave the truck. */
const THROWN_FROM = { x: 90, y: 24 }
const ARC_HEIGHT = 22

export type Thrown = "bag" | "anvil" | "fish" | "pot"

export interface Flight {
  kind: Thrown
  /** Where it lands, at the height of the penguin's flippers. */
  to: number
  /** Seconds in the air so far, and in all. */
  flown: number
  duration: number
}

/** Where something is on its way, along an arc from the truck. */
export function placeOf({ to, flown, duration }: Flight) {
  const share = flown / duration
  return {
    x: THROWN_FROM.x + (to - THROWN_FROM.x) * share,
    y: THROWN_FROM.y + (CATCH_HEIGHT - THROWN_FROM.y) * share - ARC_HEIGHT * 4 * share * (1 - share),
  }
}

/** Bags of coffee in each level's truck. */
export const bagsIn = (level: number) => 15 + 5 * level
/** Other things join the bags from the second level on: first anvils, then fish, then flower pots. */
const HAZARDS: Thrown[] = ["anvil", "fish", "pot"]

/**
 * A truck throws bags of coffee, and from the second level other things as well. The penguin catches the bags and
 * carries them to the platform on the left. Being hit by anything else, or carrying too many bags, costs a life.
 */
export class CoffeeCatch implements ArcadeGame {
  readonly #random: () => number
  #x = (PLATFORM_EDGE + TRUCK_EDGE) / 2
  #carried = 0
  #flights: Flight[] = []
  #bagsLeft = 0
  #untilThrow = 0
  #lives = START_LIVES
  #level = 0
  #score = 0
  #hasWon = false

  constructor(random: () => number = Math.random) {
    this.#random = random
    this.#nextLevel()
  }

  /** Where the penguin stands. */
  get x() {
    return this.#x
  }
  /** How many bags the penguin carries. */
  get carried() {
    return this.#carried
  }
  get flights(): readonly Flight[] {
    return this.#flights
  }
  /** Bags still in the truck. */
  get bagsLeft() {
    return this.#bagsLeft
  }
  get lives() {
    return this.#lives
  }
  get level() {
    return this.#level
  }
  get score() {
    return this.#score
  }
  get hasWon() {
    return this.#hasWon
  }
  get isOver() {
    return this.#lives === 0 || this.#hasWon
  }

  press() {} // holding a key is enough

  advance(seconds: number, held: ReadonlySet<Key>) {
    if (this.isOver) return
    const way = Number(held.has("right")) - Number(held.has("left"))
    const speed = WALK_SPEED * (1 - SLOWER_PER_BAG * this.#carried)
    this.#x = Math.max(PLATFORM_EDGE, Math.min(TRUCK_EDGE, this.#x + way * speed * seconds))
    if (this.#x === PLATFORM_EDGE) {
      this.#score += this.#carried * BAG_POINTS
      this.#carried = 0
    }
    this.#untilThrow -= seconds
    if (this.#untilThrow <= 0 && this.#bagsLeft > 0) this.#throw()
    for (const flight of this.#flights) flight.flown += seconds
    for (const flight of this.#flights.filter(({ flown, duration }) => flown >= duration)) this.#land(flight)
    if (this.#bagsLeft === 0 && this.#flights.length === 0) this.#nextLevel()
  }

  #nextLevel() {
    if (this.#level === LEVELS) {
      this.#hasWon = true
      return
    }
    this.#level++
    this.#bagsLeft = bagsIn(this.#level)
    this.#untilThrow = 1.5
  }

  #throw() {
    const hazards = HAZARDS.slice(0, this.#level - 1)
    const isHazard = hazards.length > 0 && this.#random() < 0.1 + 0.05 * hazards.length
    const kind = isHazard ? hazards[Math.floor(this.#random() * hazards.length)]! : "bag"
    if (kind === "bag") this.#bagsLeft--
    const to = PLATFORM_EDGE + 4 + this.#random() * (TRUCK_EDGE - PLATFORM_EDGE - 8)
    this.#flights.push({ kind, to, flown: 0, duration: 2.2 - 0.2 * this.#level + 0.4 * this.#random() })
    this.#untilThrow = 1.5 - 0.17 * this.#level
  }

  #land(flight: Flight) {
    this.#flights = this.#flights.filter((each) => each !== flight)
    if (Math.abs(flight.to - this.#x) > REACH) return // it falls to the floor
    if (flight.kind === "bag") this.#carried++
    if (flight.kind === "bag" && this.#carried <= MOST_BAGS) return
    this.#lives--
    this.#carried = 0
  }
}
