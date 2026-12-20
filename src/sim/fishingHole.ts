import { type ArcadeGame, type Box, type Key, touches } from "./arcade"

// The game loop of the original's Ice Fishing: a worm goes down through a hole in the ice, fish bite it and are pulled
// out one at a time, and more and more dangers come as more fish are caught. After 60 fish, the big fish comes.

export const WIDTH = 75
export const HEIGHT = 100
/** The top of the water, where caught fish are taken off the hook and new worms put on. */
export const SURFACE = 22
/** Caught fish that bring each danger, and the big fish at the end. */
export const FISH_FOR = { jellyfish: 5, shark: 19, crab: 37, bigFish: 60 }
const START_WORMS = 3
/** What the original paid for a fish, and for the big fish. */
const FISH_POINTS = 4
const BIG_FISH_POINTS = 100
/** Units per second. */
const HOOK_SPEED = 45
const CRAB_SPEED = 10
/** Seconds the crab waits by the hole before it cuts the line. */
const CRAB_WAIT = 2
/** How fast barrels, boots and worm tins drift sideways as they sink, in units per second. */
const SINKER_DRIFT = 5
/** The deepest and shallowest anything swims. */
const DEPTHS = { top: SURFACE + 9, bottom: HEIGHT - 6 }

export type Swimmer = "fish" | "jellyfish" | "barrel" | "boot" | "shark" | "worms" | "bigFish"

export interface Visitor extends Box {
  kind: Swimmer
  /** Units per second, sideways and down. */
  speed: number
  sinking: number
}

/** The crab walks along the underside of the ice to the hole, waits there and walks back. */
export interface Crab extends Box {
  /** 1 or -1: which way it walks. */
  way: number
  /** Seconds it has waited by the hole. */
  waited: number
}

const SIZES: Record<Swimmer, { width: number; height: number }> = {
  fish: { width: 8, height: 4 },
  jellyfish: { width: 6, height: 7 },
  barrel: { width: 6, height: 7 },
  boot: { width: 6, height: 6 },
  shark: { width: 18, height: 7 },
  worms: { width: 5, height: 5 },
  bigFish: { width: 20, height: 9 },
}

/** Gone past the side of the screen, or sunk below it. */
const isAway = ({ x, y, width }: Box) => Math.abs(x - WIDTH / 2) > (WIDTH + width) / 2 + 1 || y > HEIGHT + 5

/**
 * The hook goes up and down. A fish bites the worm and counts once it is out of the water. Barrels and boots knock a
 * fish off the hook. Jellyfish shock the line wherever they touch it, sharks bite the hook, and the crab waits by the
 * hole and then cuts the line, unless the hook is out of the water by then: each of these takes the worm, and any
 * fish. A tin of worms gives one more. Without worms the game is over; the big fish, which only bites a fish on the hook, wins it.
 */
export class FishingHole implements ArcadeGame {
  readonly hook: Box = { x: WIDTH / 2, y: SURFACE, width: 3, height: 4 }
  readonly #random: () => number
  #goal: number | undefined
  #visitors: Visitor[] = []
  #crab: Crab | undefined
  #untilNext = 1
  #untilCrab = 0
  #worms = START_WORMS
  #isBaited = true
  #hasFish = false
  #caught = 0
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
  /** Worms left, with the one on the hook. */
  get worms() {
    return this.#worms
  }
  get isBaited() {
    return this.#isBaited
  }
  get hasFish() {
    return this.#hasFish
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
    return this.#worms === 0 || this.#hasWon
  }

  press(_key: Key) {
    this.#goal = undefined // the keys take over from pointing
  }

  /** The hook goes to a depth by itself, until a key is pressed. */
  aim(depth: number) {
    this.#goal = depth
  }

  advance(seconds: number, held: ReadonlySet<Key>) {
    if (this.isOver) return
    this.#moveHook(seconds, held)
    this.#untilNext -= seconds
    if (this.#untilNext <= 0) this.#send()
    for (const visitor of this.#visitors) {
      visitor.x += visitor.speed * seconds
      visitor.y += visitor.sinking * seconds
      const isLeaving = Math.sign(visitor.speed) === Math.sign(visitor.x - WIDTH / 2)
      if (visitor.kind === "bigFish" && isLeaving && isAway(visitor)) visitor.speed *= -1 // it comes back until caught
    }
    this.#moveCrab(seconds)
    for (const visitor of this.#visitors.filter((each) => this.#meets(each))) this.#meet(visitor)
    this.#visitors = this.#visitors.filter((visitor) => visitor.kind === "bigFish" || !isAway(visitor))
  }

  #moveHook(seconds: number, held: ReadonlySet<Key>) {
    const way = Number(held.has("down")) - Number(held.has("up"))
    const step = HOOK_SPEED * seconds
    const goal = way !== 0 || this.#goal === undefined ? this.hook.y + way * step : this.#goal
    const y = this.hook.y + Math.max(-step, Math.min(step, goal - this.hook.y))
    this.hook.y = Math.max(SURFACE, Math.min(DEPTHS.bottom, y))
    if (this.hook.y > SURFACE + 1) return
    if (this.#hasFish) this.#caught++
    this.#hasFish = false
    this.#isBaited = true
  }

  /** Sends a fish, or something else that has come by now. */
  #send() {
    this.#untilNext = 0.9 + 0.8 * this.#random()
    const kinds: Swimmer[] = ["fish", "fish", "fish", "fish", "barrel", "boot", "worms"]
    if (this.#caught >= FISH_FOR.jellyfish) kinds.push("jellyfish", "jellyfish")
    if (this.#caught >= FISH_FOR.shark) kinds.push("shark")
    if (this.#caught >= FISH_FOR.bigFish && !this.#visitors.some(({ kind }) => kind === "bigFish"))
      kinds.push("bigFish")
    const kind = kinds[Math.floor(this.#random() * kinds.length)]!
    const fromLeft = this.#random() < 0.5
    const { width, height } = SIZES[kind]
    const way = fromLeft ? 1 : -1
    if (kind === "barrel" || kind === "boot" || kind === "worms") {
      // Dropped in at the surface, beside the hole: it drifts toward the line as it sinks, and reaches it at a depth
      // that depends on how far away it was dropped and how fast it sinks.
      const x = WIDTH / 2 - way * (6 + 30 * this.#random())
      const sinking = 6 + 4 * this.#random()
      this.#visitors.push({ kind, x, y: SURFACE + height / 2, width, height, speed: way * SINKER_DRIFT, sinking })
      return
    }
    const speed = { shark: 24, bigFish: 9 }[kind as string] ?? 9 + 6 * this.#random()
    const y = DEPTHS.top + this.#random() * (DEPTHS.bottom - DEPTHS.top)
    this.#visitors.push({
      kind,
      x: WIDTH / 2 - (way * (WIDTH + width)) / 2,
      y,
      width,
      height,
      speed: way * speed,
      sinking: 0,
    })
  }

  #moveCrab(seconds: number) {
    this.#untilCrab -= seconds
    if (!this.#crab) {
      if (this.#caught < FISH_FOR.crab || this.#untilCrab > 0) return
      const way = this.#random() < 0.5 ? 1 : -1
      this.#crab = { x: WIDTH / 2 - way * (WIDTH / 2 + 5), y: SURFACE + 3, width: 9, height: 5, way, waited: 0 }
    }
    const crab = this.#crab
    const byHole = WIDTH / 2 - crab.way * 5
    if (crab.waited === 0 && crab.way * (byHole - crab.x) > 0) crab.x += crab.way * CRAB_SPEED * seconds
    else if (crab.waited < CRAB_WAIT) {
      crab.waited += seconds
      if (crab.waited >= CRAB_WAIT && this.hook.y > SURFACE + 1) this.#loseWorm()
    } else crab.x -= crab.way * CRAB_SPEED * seconds
    if (crab.waited >= CRAB_WAIT && isAway(crab)) {
      this.#crab = undefined
      this.#untilCrab = 8 + 8 * this.#random()
    }
  }

  /** Jellyfish touch the whole line; everything else only the hook. */
  #meets(visitor: Visitor) {
    if (visitor.kind !== "jellyfish") return touches(visitor, this.hook)
    const line = { x: this.hook.x, y: (SURFACE + this.hook.y) / 2, width: 1, height: this.hook.y - SURFACE + 2 }
    return touches(visitor, line)
  }

  #meet(visitor: Visitor) {
    const take = () => (this.#visitors = this.#visitors.filter((each) => each !== visitor))
    switch (visitor.kind) {
      case "fish":
        if (!this.#isBaited || this.#hasFish) return // it swims on
        this.#hasFish = true
        return take()
      case "bigFish":
        if (this.#hasFish) this.#hasWon = true // it only bites a fish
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

  /** Something took the worm, and any fish with it. A new worm goes on at the surface. */
  #loseWorm() {
    if (!this.#isBaited) return
    this.#worms--
    this.#isBaited = this.#hasFish = false
  }
}
