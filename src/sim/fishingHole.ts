import { type ArcadeGame, type Box, type Key, touches } from "./arcade"

// The game loop of the original's Ice Fishing, with its sizes and speeds measured from play: a worm goes down
// through a hole in the ice, fish bite it and are pulled up and landed one at a time, and more and more dangers come
// as more fish are caught. After 60 fish, the big fish comes.

/** The screen's width and height, in the game's units: the original's shape, with ice along the top and water below. */
export const WIDTH = 100
export const HEIGHT = 63
/** The top of the water, under the ice. */
export const SURFACE = 21
/** Where the line goes down through the hole. */
export const HOLE_X = 48
/** Caught fish that bring each danger, and the big fish at the end. */
export const FISH_FOR = { jellyfish: 10, shark: 22, crab: 40, bigFish: 60 }
/** Caught fish at which a banner warns of each danger, a little before it comes. */
export const WARNED_AT = { jellyfish: 6, shark: 20, crab: 36 }
/** Seconds between tins of worms swimming by, at least and at most: they are rare. */
const TINS_EVERY = [60, 90] as const
/** How far above a shark's back it reaches to bite. */
export const SHARK_REACH = 3.5
const START_WORMS = 3
/** What the original paid for a fish, and for the big fish. */
const FISH_POINTS = 4
const BIG_FISH_POINTS = 100
/** How high and low the hook goes: up out of the hole, and down to the bottom. */
export const HOOK_RANGE = { top: 13, bottom: HEIGHT - 2 }
/** Where a fish on the hook hangs, head up: how far its middle is below the hook, and its size. */
export const HOOKED_FISH = { below: 9, width: 7, height: 16 }
/** Units per second, for the hook moved with the keys. A pointer is followed at once, as in the original. */
const HOOK_SPEED = 60
/**
 * The crab's size and speed; how far beyond the side of the screen it starts, and how far from the hole it stops; the
 * seconds it waits there before it cuts the line; and the seconds before it comes back, at least and at most.
 */
const CRAB = { width: 12, height: 6, speed: 8, startsOut: 10, stopsAt: 8, wait: 3, every: [8, 16] } as const

/** The dangers, in the order they come. */
const DANGERS = ["jellyfish", "shark", "crab"] as const
export type Danger = (typeof DANGERS)[number]
export type Swimmer = "fish" | "jellyfish" | "barrel" | "boot" | "shark" | "worms" | "bigFish" | "banner"

interface Swimming extends Box {
  /** Units per second: positive to the right. */
  speed: number
  /** The depth it swims at. Jellyfish bob above and below it. */
  depth: number
  /** Seconds since it came. */
  age: number
}

/** A banner, towed by a little fish, that warns of a danger. */
export interface Banner extends Swimming {
  kind: "banner"
  warning: Danger
}

/** Whatever swims across: a banner, or a thing that may meet the hook. */
export type Visitor = Banner | (Swimming & { kind: Exclude<Swimmer, "banner"> })

/** The crab walks along the underside of the ice to the hole, waits there and walks back. */
export interface Crab extends Box {
  /** 1 or -1: which way it walks. */
  way: number
  /** Seconds it has waited by the hole. */
  waited: number
}

/**
 * Each one's size, its usual speed, and the depths it swims between. Fish and sharks each swim at a pace of their own,
 * between `paces` times the usual speed.
 */
const KINDS: Record<
  Swimmer,
  { width: number; height: number; speed: number; depths: [number, number]; paces?: [number, number] }
> = {
  fish: { width: 18, height: 6, speed: 22, depths: [24, 60], paces: [0.5, 1.4] },
  jellyfish: { width: 11, height: 11, speed: 17, depths: [34, 58] },
  barrel: { width: 12, height: 16, speed: 12, depths: [30, 54] },
  boot: { width: 13, height: 12, speed: 12, depths: [28, 56] },
  shark: { width: 66, height: 24, speed: 42, depths: [44, 50], paces: [0.75, 1.25] },
  worms: { width: 8, height: 11, speed: 10, depths: [28, 56] },
  bigFish: { width: 48, height: 18, speed: 7, depths: [27, 44] },
  banner: { width: 58, height: 9, speed: 8, depths: [40, 48] }, // the banner, and the fish towing it
}

/**
 * How often each thing is sent, against the others that may come by then, and how many caught fish bring it. Tins of
 * worms come on their own.
 */
const SENT: { kind: Exclude<Swimmer, "banner" | "worms">; weight: number; from: number }[] = [
  { kind: "fish", weight: 8, from: 0 },
  { kind: "barrel", weight: 1, from: 0 },
  { kind: "boot", weight: 1, from: 0 },
  { kind: "jellyfish", weight: 2, from: FISH_FOR.jellyfish },
  { kind: "shark", weight: 1, from: FISH_FOR.shark },
  { kind: "bigFish", weight: 1, from: FISH_FOR.bigFish },
]

/** Gone past the side of the screen. */
const isAway = ({ x, width }: Box) => Math.abs(x - WIDTH / 2) > (WIDTH + width) / 2 + 1

/**
 * Everything swims across, and the hook goes up and down. A fish bites the worm, and is landed by raising it out of
 * the water and clicking. Barrels and boots knock a fish off the hook. Jellyfish shock the line wherever they touch
 * it, sharks bite the hook, and the crab waits by the hole and then cuts the line, unless the hook is out of the water
 * by then: each of these takes the worm, and any fish. Then a click with the hook out of the water puts on a new one.
 * A tin swimming by gives one more worm. With no worm left to put on, the game is over; the big fish, which only bites
 * a fish on the hook, wins it.
 */
export class FishingHole implements ArcadeGame {
  readonly hook: Box = { x: HOLE_X, y: SURFACE + 8, width: 3, height: 3 }
  readonly #random: () => number
  #visitors: Visitor[] = []
  #crab: Crab | undefined
  #untilNext = 1
  #untilCrab = 0
  #untilTin: number = TINS_EVERY[0]
  #worms = START_WORMS
  #isBaited = true
  #hasFish = false
  #caught = 0
  readonly #warned = new Set<Danger>()
  #hasWon = false

  constructor(random: () => number = Math.random) {
    this.#random = random
  }

  get visitors(): readonly Visitor[] {
    return this.#visitors
  }
  get crab(): Readonly<Crab> | undefined {
    return this.#crab
  }
  /** Worms left to put on, besides the one on the hook. */
  get worms() {
    return this.#worms
  }
  get isBaited() {
    return this.#isBaited
  }
  get hasFish() {
    return this.#hasFish
  }
  get isOutOfWater() {
    return this.hook.y < SURFACE
  }
  get caught() {
    return this.#caught
  }
  /** Goes up with each new danger, and last with the big fish. */
  get level() {
    return 1 + Object.values(FISH_FOR).filter((fish) => this.#caught >= fish).length
  }
  get score() {
    return this.#caught * FISH_POINTS + (this.#hasWon ? BIG_FISH_POINTS : 0)
  }
  get hasWon() {
    return this.#hasWon
  }
  get isOver() {
    return (this.#worms === 0 && !this.#isBaited) || this.#hasWon
  }

  /** The space bar does what a click does. */
  press(key: Key) {
    if (key === "fire") this.click()
  }

  /** The hook goes to the depth of the mouse or a finger, as far as it can. */
  aim(depth: number) {
    if (!this.isOver) this.hook.y = Math.max(HOOK_RANGE.top, Math.min(HOOK_RANGE.bottom, depth))
  }

  /** With the hook out of the water, a click lands the fish on it, or puts on a new worm. */
  click() {
    if (!this.isOutOfWater || this.isOver) return
    if (this.#hasFish) {
      this.#caught++
      this.#hasFish = false
    } else if (!this.#isBaited) {
      this.#worms--
      this.#isBaited = true
    }
  }

  advance(seconds: number, held: ReadonlySet<Key>) {
    if (this.isOver) return
    const way = Number(held.has("down")) - Number(held.has("up"))
    if (way !== 0) this.aim(this.hook.y + way * HOOK_SPEED * seconds)
    this.#untilNext -= seconds
    if (this.#untilNext <= 0) this.#send()
    this.#untilTin -= seconds
    if (this.#untilTin <= 0) {
      this.#untilTin = TINS_EVERY[0] + (TINS_EVERY[1] - TINS_EVERY[0]) * this.#random()
      this.#visitors.push({ kind: "worms", ...this.#comeIn("worms") })
    }
    for (const visitor of this.#visitors) {
      visitor.age += seconds
      visitor.x += visitor.speed * seconds
      visitor.y = visitor.kind === "jellyfish" ? visitor.depth + 3 * Math.sin(visitor.age * 2) : visitor.depth
      const isLeaving = Math.sign(visitor.speed) === Math.sign(visitor.x - WIDTH / 2)
      if (visitor.kind === "bigFish" && isLeaving && isAway(visitor)) visitor.speed *= -1 // it comes back until caught
    }
    this.#moveCrab(seconds)
    // One at a time, each against what the others have done: a barrel that knocks the fish off first leaves the big
    // fish nothing to bite, and once the game is over nothing more happens.
    for (const visitor of this.#visitors) if (!this.isOver && this.#meets(visitor)) this.#meet(visitor)
    this.#visitors = this.#visitors.filter((visitor) => visitor.kind === "bigFish" || !isAway(visitor))
  }

  /** Sends a banner warning of the next danger, a fish, or something else that has come by now. */
  #send() {
    this.#untilNext = 0.6 + 0.8 * this.#random()
    const warning = DANGERS.find((danger) => !this.#warned.has(danger) && this.#caught >= WARNED_AT[danger])
    if (warning) {
      this.#warned.add(warning)
      this.#visitors.push({ kind: "banner", warning, ...this.#comeIn("banner") })
      return
    }
    const hasBigFish = this.#visitors.some(({ kind }) => kind === "bigFish")
    const may = SENT.filter(({ kind, from }) => this.#caught >= from && !(kind === "bigFish" && hasBigFish))
    let roll = this.#random() * may.reduce((sum, { weight }) => sum + weight, 0)
    const { kind } = may.find(({ weight }) => (roll -= weight) < 0)!
    this.#visitors.push({ kind, ...this.#comeIn(kind) })
  }

  /** Where and how something comes in: from one side, at a depth and pace of its own. */
  #comeIn(kind: Swimmer): Swimming {
    // Banners are read left to right, and the big fish first comes from the left.
    const way = kind === "banner" || kind === "bigFish" || this.#random() < 0.5 ? 1 : -1
    const { width, height, speed, depths, paces } = KINDS[kind]
    const depth = depths[0] + this.#random() * (depths[1] - depths[0])
    const x = WIDTH / 2 - (way * (WIDTH + width)) / 2
    const pace = paces ? paces[0] + (paces[1] - paces[0]) * this.#random() : 1
    return { x, y: depth, depth, width, height, speed: way * pace * speed, age: 0 }
  }

  #moveCrab(seconds: number) {
    this.#untilCrab -= seconds
    if (!this.#crab) {
      if (this.#caught < FISH_FOR.crab || this.#untilCrab > 0) return
      const way = this.#random() < 0.5 ? 1 : -1
      const { width, height } = CRAB
      this.#crab = { x: HOLE_X - way * (WIDTH / 2 + CRAB.startsOut), y: SURFACE + 3, width, height, way, waited: 0 }
    }
    const crab = this.#crab
    const byHole = HOLE_X - crab.way * CRAB.stopsAt
    if (crab.waited === 0 && crab.way * (byHole - crab.x) > 0) crab.x += crab.way * CRAB.speed * seconds
    else if (crab.waited < CRAB.wait) {
      crab.waited += seconds
      if (crab.waited >= CRAB.wait && !this.isOutOfWater) this.#loseWorm()
    } else crab.x -= crab.way * CRAB.speed * seconds
    if (crab.waited >= CRAB.wait && isAway(crab)) {
      this.#crab = undefined
      this.#untilCrab = CRAB.every[0] + (CRAB.every[1] - CRAB.every[0]) * this.#random()
    }
  }

  /**
   * Nothing meets the hook out of the water, and banners never do. Jellyfish touch the whole line in the water, the big
   * fish only the fish on the hook, and barrels and boots the hook or the fish on it; everything else only the hook.
   */
  #meets(visitor: Visitor) {
    const { hook } = this
    if (this.isOutOfWater || visitor.kind === "banner") return false
    const touchesFish = () =>
      this.#hasFish && touches(visitor, { ...HOOKED_FISH, x: hook.x, y: hook.y + HOOKED_FISH.below })
    switch (visitor.kind) {
      case "shark":
        return touches({ ...visitor, y: visitor.y - SHARK_REACH / 2, height: visitor.height + SHARK_REACH }, hook)
      case "jellyfish":
        return touches(visitor, { x: hook.x, y: (SURFACE + hook.y) / 2, width: 1, height: hook.y - SURFACE + 2 })
      case "bigFish":
        return touchesFish()
      case "barrel":
      case "boot":
        return touchesFish() || touches(visitor, hook)
      default:
        return touches(visitor, hook)
    }
  }

  #meet(visitor: Visitor) {
    const take = () => (this.#visitors = this.#visitors.filter((each) => each !== visitor))
    switch (visitor.kind) {
      case "fish":
        if (!this.#isBaited || this.#hasFish) return // it swims on
        this.#hasFish = true
        return take()
      case "bigFish":
        this.#hasWon = true
        return
      case "worms":
        this.#worms++
        return take()
      case "barrel":
      case "boot":
        this.#hasFish = false
        return
      default:
        return this.#loseWorm()
    }
  }

  /** Something took the worm, and any fish with it. */
  #loseWorm() {
    this.#isBaited = this.#hasFish = false
  }
}
