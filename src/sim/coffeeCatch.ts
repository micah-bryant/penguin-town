import type { ArcadeGame, Key } from "./arcade"

// The game loop of the original's Bean Counters, with its sizes and timings measured from play: a truck throws bags of
// coffee, which the penguin catches and drops off one at a time on the platform. Enough bags on the platform empty the
// truck, and the next one comes.

/** The screen's width and height, in the game's units: the original's shape. */
export const WIDTH = 100
export const HEIGHT = 63
/** The farthest left the penguin goes, where it stands by the platform to drop off bags. */
export const PLATFORM_EDGE = 24
/** The farthest right the penguin goes, in front of the truck. */
export const TRUCK_EDGE = 73
/** Where the penguin's flippers are, which is where things are caught. */
const CATCH_HEIGHT = 37
/** The floor, where what is missed falls and the penguin stands. */
export const FLOOR = 56
/** More than this many bags at once, and the penguin falls under them. */
export const MOST_BAGS = 5
const START_LIVES = 3
/** Units per second when walking with the keys. A pointer is followed at once, as in the original. */
const WALK_SPEED = 60
/** How far right of the platform's edge the penguin still stands by the platform. */
const BY_PLATFORM = 1
/** How far from the penguin's middle a bag or an extra life is caught: the original is generous. */
const REACH = 12
/** Where things leave the truck. */
const THROWN_FROM = { x: 81, y: 24 }
/** How far above a straight line to where it lands a throw arcs, at the middle of its flight. */
const RISE = 14
/** Seconds the penguin lies flattened after a hit, and the truck waits. */
export const DAZED = 4.5
/** Seconds an empty truck takes to drive off and a full one to come in. */
export const CHANGE = 4.5
/** Seconds that what falls to the floor lies there. */
export const LYING = 1.5
/**
 * Each truck in turn: the seconds between its throws on average, from half to one and a half times as long, and how
 * many things it can have in the air at once.
 */
const TRUCKS = [
  { pause: 1.33, inTheAir: 2 },
  { pause: 0.73, inTheAir: 2 },
  { pause: 0.65, inTheAir: 3 },
  { pause: 0.56, inTheAir: 3 },
  { pause: 0.45, inTheAir: 4 },
]
/** How many trucks there are to empty. */
export const LEVELS = TRUCKS.length

export type Thrown = "bag" | "anvil" | "fish" | "pot" | "life"

export interface Flight {
  kind: Thrown
  /** Where it comes down, at the height of the penguin's flippers. */
  to: number
  /** Seconds in the air so far. */
  flown: number
  /** Seconds from the throw until it reaches the flippers' height. */
  duration: number
  /** Missed: it falls on to the floor, and lies there a moment. */
  isMissed: boolean
}

/**
 * Where something is on its way: thrown up out of the truck, it comes down at the penguin's flippers, and if it is
 * missed, on to the floor.
 */
export function placeOf({ to, flown, duration }: Flight) {
  const share = flown / duration
  const y = THROWN_FROM.y + (CATCH_HEIGHT - THROWN_FROM.y) * share - RISE * 4 * share * (1 - share)
  return { x: THROWN_FROM.x + (to - THROWN_FROM.x) * Math.min(1, share), y: Math.min(FLOOR, y) }
}

/** The share of `duration` at which the arc in `placeOf` reaches FLOOR: the later root of its quadratic. */
const FLOOR_SHARE = (() => {
  const [a, b, c] = [4 * RISE, CATCH_HEIGHT - THROWN_FROM.y - 4 * RISE, THROWN_FROM.y - FLOOR]
  return (-b + Math.sqrt(b * b - 4 * a * c)) / (2 * a)
})()

/** Seconds since something missed reached the floor, or undefined while it is still falling. */
export function lyingFor({ flown, duration, isMissed }: Flight) {
  const landed = FLOOR_SHARE * duration
  return isMissed && flown >= landed ? flown - landed : undefined
}

/** Bags to drop off on the platform to empty a level's truck. */
export const bagsFor = (level: number) => 15 + 10 * level
/**
 * The four throws of a bag, listed from the platform to the truck: each always comes down at the same place, and the
 * nearer the truck, the sooner it lands.
 */
export const BAG_THROWS = [
  { to: 35, duration: 1.1 },
  { to: 44, duration: 1 },
  { to: 58, duration: 0.9 },
  { to: 71, duration: 0.75 },
]
/**
 * The level each other thing first comes on, where it comes down, and how far from the penguin's middle it hits. The
 * fish comes down by the platform, close enough to hit a penguin dropping off bags there. It and the flower pot come
 * down half the time `elsewhere` instead, from that level on.
 */
export const HAZARDS: {
  kind: Thrown
  from: number
  to: number
  duration: number
  reach: number
  elsewhere?: { to: number; from: number }
}[] = [
  { kind: "anvil", from: 2, to: 66, duration: 0.7, reach: 8 },
  { kind: "fish", from: 3, to: 33, duration: 1.2, reach: 13, elsewhere: { to: 46, from: 4 } },
  { kind: "pot", from: 4, to: 50, duration: 1.1, reach: 8, elsewhere: { to: 35, from: 4 } },
]
/** Where the extra life comes down, and after how long. */
export const LIFE = { to: 51, duration: 1.2 }
/**
 * How many throws there are to pick from, all as likely: the bag throws, the extra life, and the hazards, in that
 * order. When the life or a hazard may not come, a bag comes instead, as if the bag throws were listed again there.
 */
export const THROWS = BAG_THROWS.length + 1 + HAZARDS.length
/** Points for a bag caught. One dropped off earns one more than the truck's number. */
const CAUGHT = 2
/** Points taken off for a bag missed, unless the penguin lies flattened. */
const MISSED = 2

/**
 * Bags score when they are caught and again when they are dropped off, and a missed one costs points. Anvils come as
 * well from the second truck, fish from the third and flower pots from the fourth, one of each at a time. Being hit by
 * one, or catching a sixth bag, costs a life and every bag carried, and the penguin lies flattened a moment while the
 * rest falls past and nothing new is thrown. On the third and fifth levels, one extra life comes, and comes again if it
 * is missed.
 */
export class CoffeeCatch implements ArcadeGame {
  readonly #random: () => number
  #x = (PLATFORM_EDGE + TRUCK_EDGE) / 2
  #carried = 0
  #delivered = 0
  #flights: Flight[] = []
  #untilThrow = 1
  #hitBy: Thrown | undefined
  #dazed = 0
  #changing = 0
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
    // The last flattening plays out before the game is over.
    return (this.#lives === 0 && this.#dazed <= 0) || this.#hasWon
  }
  get isAtPlatform() {
    return this.#x <= PLATFORM_EDGE + BY_PLATFORM
  }
  /** Seconds until the penguin, flattened by a hit, is up again. */
  get dazed() {
    return this.#dazed
  }
  /** What flattened the penguin last: a bag when it caught too many. */
  get hitBy() {
    return this.#hitBy
  }
  /** Seconds until the next truck is ready, while an empty one drives off. */
  get changing() {
    return this.#changing
  }

  /** The space bar drops off a bag at the platform. */
  press(key: Key) {
    if (key === "fire") this.dropOff()
  }

  /** The penguin goes where the mouse or a finger is, as far as it can. */
  aim(x: number) {
    if (this.#dazed <= 0 && !this.isOver) this.#x = Math.max(PLATFORM_EDGE, Math.min(TRUCK_EDGE, x))
  }

  /** Puts one bag on the platform, if the penguin is there with one. */
  dropOff() {
    if (this.isOver || this.#dazed > 0 || !this.isAtPlatform || this.#carried === 0) return
    this.#carried--
    this.#delivered++
    this.#score += this.#level + 1
    if (this.#delivered < bagsFor(this.#level)) return
    if (this.#level === LEVELS) this.#hasWon = true
    else this.#nextLevel()
  }

  advance(seconds: number, held: ReadonlySet<Key>) {
    if (this.isOver) return
    this.#dazed = Math.max(0, this.#dazed - seconds)
    this.#changing = Math.max(0, this.#changing - seconds)
    if (this.isOver) return // the last flattening has played out: nothing more is thrown
    const way = Number(held.has("right")) - Number(held.has("left"))
    if (way !== 0) this.aim(this.#x + way * WALK_SPEED * seconds)
    if (this.#dazed <= 0 && this.#changing <= 0) {
      this.#untilThrow -= seconds
      const inTheAir = this.#flights.filter(({ isMissed }) => !isMissed).length
      if (this.#untilThrow <= 0 && inTheAir < this.#truck.inTheAir) this.#throw()
    }
    for (const flight of this.#flights) flight.flown += seconds
    const down = this.#flights.filter(({ flown, duration, isMissed }) => !isMissed && flown >= duration)
    for (const flight of down) this.#comeDown(flight)
    this.#flights = this.#flights.filter((flight) => (lyingFor(flight) ?? 0) < LYING)
  }

  get #truck() {
    return TRUCKS[this.#level - 1]!
  }

  #nextLevel() {
    this.#level++
    this.#delivered = 0
    this.#hasLife = this.#level % 2 === 1 // the third and fifth levels
    // What is in the air goes with the truck; what was missed falls and fades as usual.
    this.#flights = this.#flights.filter(({ isMissed }) => isMissed)
    this.#changing = CHANGE
    this.#untilThrow = 0 // the new truck throws as soon as it is in place
  }

  /** Throws a bag, or one of the things that join it on later levels, which are never two of a kind at once. */
  #throw() {
    this.#untilThrow = this.#truck.pause * (0.5 + this.#random())
    const roll = Math.floor(this.#random() * THROWS)
    const isLife = roll === BAG_THROWS.length
    const hazard = HAZARDS[roll - BAG_THROWS.length - 1]
    const isOut = (kind: Thrown) => this.#flights.some((flight) => flight.kind === kind && !flight.isMissed)
    let throwing: { kind: Thrown; to: number; duration: number }
    if (isLife && this.#hasLife) {
      throwing = { kind: "life", ...LIFE }
      this.#hasLife = false
    } else if (hazard && this.#level >= hazard.from && !isOut(hazard.kind)) {
      const { kind, to, duration, elsewhere } = hazard
      const isElsewhere = elsewhere && this.#level >= elsewhere.from && this.#random() < 0.5
      throwing = { kind, to: isElsewhere ? elsewhere.to : to, duration }
    } else throwing = { kind: "bag", ...BAG_THROWS[roll % BAG_THROWS.length]! }
    this.#flights.push({ ...throwing, flown: 0, isMissed: false })
  }

  /** Something has come down to the penguin's flippers: it is caught there, or falls past. */
  #comeDown(flight: Flight) {
    const reach = HAZARDS.find(({ kind }) => kind === flight.kind)?.reach ?? REACH
    if (this.#dazed > 0 || Math.abs(flight.to - this.#x) > reach) {
      flight.isMissed = true
      if (flight.kind === "bag" && this.#dazed <= 0) this.#score = Math.max(0, this.#score - MISSED)
      if (flight.kind === "life") this.#hasLife = true
      return
    }
    this.#flights = this.#flights.filter((each) => each !== flight)
    if (flight.kind === "life") this.#lives++
    else if (flight.kind === "bag" && this.#carried < MOST_BAGS) {
      this.#carried++
      this.#score += CAUGHT
    } else this.#hit(flight.kind)
  }

  /** Flattened, by too many bags or something else: the life and the bags are lost. */
  #hit(by: Thrown) {
    this.#lives--
    this.#carried = 0
    this.#dazed = DAZED
    this.#hitBy = by
    this.#untilThrow = 0 // a throw as soon as the penguin is up
  }
}
