import type { ArcadeGame, Key } from "./arcade"

// The game loop of the original's Bean Counters: a truck throws bags of coffee, which the penguin catches and drops
// off one at a time on the platform. Enough bags on the platform empty the truck, and the next one comes.

export const WIDTH = 100
export const HEIGHT = 75

/** The penguin walks between the platform and the truck. It drops off bags when it stands by the platform. */
export const PLATFORM_EDGE = 14
export const TRUCK_EDGE = 86
/** Where the penguin's flippers are, which is where things are caught. */
export const CATCH_HEIGHT = 50
export const LEVELS = 5
/** More than this many bags at once, and the penguin falls under them. */
export const MOST_BAGS = 5
const START_LIVES = 3
/** Units per second when walking with the keys. A pointer is followed faster, nearly at once. */
const WALK_SPEED = 70
const FOLLOW_SPEED = 400
/** How far from the penguin's middle something can be caught. */
const REACH = 6
/** Where things leave the truck. */
const THROWN_FROM = { x: 90, y: 24 }
const ARC_HEIGHT = 22
/** Seconds without throws after a life is lost. */
const REST = 1.5

export type Thrown = "bag" | "anvil" | "fish" | "pot" | "life"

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
  const share = Math.min(1, flown / duration)
  return {
    x: THROWN_FROM.x + (to - THROWN_FROM.x) * share,
    y: THROWN_FROM.y + (CATCH_HEIGHT - THROWN_FROM.y) * share - ARC_HEIGHT * 4 * share * (1 - share),
  }
}

/** Bags to drop off on the platform to empty a level's truck. */
export const bagsFor = (level: number) => 10 * (level + 1)
/** How many things can be in the air at once, on each level. */
const IN_THE_AIR = [1, 2, 2, 3, 4]
/** The level each other thing first comes on, and where it always lands. Anvils land near the truck, fish far from it. */
const HAZARDS: { kind: Thrown; from: number; to: number }[] = [
  { kind: "anvil", from: 2, to: 74 },
  { kind: "fish", from: 3, to: 24 },
  { kind: "pot", from: 4, to: 50 },
]

/**
 * Bags score when they are caught and again when they are dropped off. From the second level on, anvils, fish and
 * flower pots come as well, one of each at a time. Being hit by one, or catching a sixth bag, costs a life and every
 * bag carried. On the third and fifth levels, one extra life comes once.
 */
export class CoffeeCatch implements ArcadeGame {
  readonly #random: () => number
  #x = (PLATFORM_EDGE + TRUCK_EDGE) / 2
  #goal: number | undefined
  #carried = 0
  #delivered = 0
  #flights: Flight[] = []
  #untilThrow = REST
  #hasLife = false
  #lives = START_LIVES
  #level = 1
  #score = 0
  #hasWon = false

  constructor(random: () => number = Math.random) {
    this.#random = random
  }

  /** Where the penguin stands. */
  get x() {
    return this.#x
  }
  /** How many bags the penguin carries. */
  get carried() {
    return this.#carried
  }
  /** Bags on the platform from this level's truck. */
  get delivered() {
    return this.#delivered
  }
  get flights(): readonly Flight[] {
    return this.#flights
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
  get isAtPlatform() {
    return this.#x <= PLATFORM_EDGE + 1
  }

  /** The space bar drops off a bag at the platform. The arrow keys take over from pointing. */
  press(key: Key) {
    if (key === "fire") this.dropOff()
    else this.#goal = undefined
  }

  /** The penguin walks to a place by itself, until a key is pressed. */
  aim(x: number) {
    this.#goal = x
  }

  /** Puts one bag on the platform, if the penguin is there with one. */
  dropOff() {
    if (this.isOver || !this.isAtPlatform || this.#carried === 0) return
    this.#carried--
    this.#delivered++
    this.#score += 3 * this.#level
    if (this.#delivered < bagsFor(this.#level)) return
    if (this.#level === LEVELS) this.#hasWon = true
    else this.#nextLevel()
  }

  advance(seconds: number, held: ReadonlySet<Key>) {
    if (this.isOver) return
    this.#walk(seconds, held)
    this.#untilThrow -= seconds
    if (this.#untilThrow <= 0 && this.#flights.length < IN_THE_AIR[this.#level - 1]!) this.#throw()
    for (const flight of this.#flights) flight.flown += seconds
    const landed = this.#flights.filter(({ flown, duration }) => flown >= duration)
    for (const flight of landed) if (this.#flights.includes(flight)) this.#land(flight) // not if a hit cleared the air
  }

  #walk(seconds: number, held: ReadonlySet<Key>) {
    const way = Number(held.has("right")) - Number(held.has("left"))
    const goal = way !== 0 || this.#goal === undefined ? this.#x + way * WALK_SPEED * seconds : this.#goal
    const step = FOLLOW_SPEED * seconds
    const x = this.#x + Math.max(-step, Math.min(step, goal - this.#x))
    this.#x = Math.max(PLATFORM_EDGE, Math.min(TRUCK_EDGE, x))
  }

  #nextLevel() {
    this.#level++
    this.#delivered = 0
    this.#hasLife = this.#level % 2 === 1 // the third and fifth levels
    this.#rest()
  }

  /** Clears the air, and gives the player a moment before the next throw. */
  #rest() {
    this.#flights = []
    this.#untilThrow = REST
  }

  /** Throws a bag, or one of the things that join it on later levels, which never come two at a time. */
  #throw() {
    this.#untilThrow = 0.55 - 0.07 * this.#level + 0.3 * this.#random()
    const roll = Math.floor(this.#random() * 8)
    const isOut = (kind: Thrown) => this.#flights.some((flight) => flight.kind === kind)
    const hazard = HAZARDS[roll - 5]
    let to = PLATFORM_EDGE + 6 + this.#random() * (TRUCK_EDGE - PLATFORM_EDGE - 10)
    let kind: Thrown
    if (roll < 4) kind = "bag"
    else if (roll === 4 && this.#hasLife) {
      kind = "life"
      this.#hasLife = false
    } else if (hazard && this.#level >= hazard.from && !isOut(hazard.kind)) ({ kind, to } = hazard)
    else return // nothing this time
    this.#flights.push({ kind, to, flown: 0, duration: 0.9 + 0.45 * this.#random() })
  }

  #land(flight: Flight) {
    this.#flights = this.#flights.filter((each) => each !== flight)
    if (Math.abs(flight.to - this.#x) > REACH) return // it falls to the floor
    if (flight.kind === "life") this.#lives++
    else if (flight.kind === "bag" && this.#carried < MOST_BAGS) {
      this.#carried++
      this.#score += 2 * this.#level
    } else {
      this.#lives--
      this.#carried = 0
      this.#rest()
    }
  }
}
