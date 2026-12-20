import { type ArcadeGame, type Box, type Key, touches } from "./arcade"

// Like the original's Ice Fishing: lower a worm through a hole in the ice, catch fish and dodge everything else.

export const WIDTH = 75
export const HEIGHT = 100
/** The top of the water, where caught fish are taken off the hook and new worms put on. */
export const SURFACE = 22
/** Below this, the crab cuts the line. */
export const CRAB_DEPTH = 90
/** Fish that swim past before the big fish comes. */
export const SCHOOL = 40
const START_WORMS = 3
const FISH_POINTS = 10
const BIG_FISH_POINTS = 200
/** Units per second. */
const HOOK_SPEED = 40

export type Swimmer = "fish" | "jellyfish" | "barrel" | "boot" | "shark" | "worms" | "bigFish"

export interface Visitor extends Box {
  kind: Swimmer
  /** Units per second, sideways and down. */
  speed: number
  sinking: number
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
/** How often each comes, out of all that come. Sharks only come from the second level on. */
const CHANCES: [Swimmer, number][] = [
  ["fish", 0.6],
  ["jellyfish", 0.13],
  ["barrel", 0.08],
  ["boot", 0.07],
  ["shark", 0.07],
  ["worms", 0.05],
]

/** Gone past the side of the screen, or sunk below it. */
const isAway = ({ x, y, width }: Visitor) => Math.abs(x - WIDTH / 2) > (WIDTH + width) / 2 + 1 || y > HEIGHT + 5

/**
 * The hook goes up and down through a hole in the ice. A fish bites the worm, and counts once it is pulled out.
 * Jellyfish, sharks, barrels, boots and the crab at the bottom each take the worm, and any fish on the hook.
 * Swimming worm tins give another worm. After a school of fish, a big fish comes: a fish on the hook is bait for it.
 */
export class FishingHole implements ArcadeGame {
  readonly hook: Box = { x: WIDTH / 2, y: SURFACE, width: 3, height: 4 }
  readonly #random: () => number
  #aim: number | undefined
  #visitors: Visitor[] = []
  #untilNext = 1
  #fishSent = 0
  #worms = START_WORMS
  #isBaited = true
  #hasFish = false
  #caught = 0
  #score = 0
  #hasWon = false
  #isDone = false

  constructor(random: () => number = Math.random) {
    this.#random = random
  }

  get visitors(): readonly Visitor[] {
    return this.#visitors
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
  /** Goes up with every ten fish that swam past, and everything comes faster. */
  get level() {
    return 1 + Math.floor(this.#fishSent / 10)
  }
  get score() {
    return this.#score
  }
  get hasWon() {
    return this.#hasWon
  }
  get isOver() {
    return this.#worms === 0 || this.#isDone
  }

  press(_key: Key) {
    this.#aim = undefined // the keys take over
  }

  /** The hook goes to a depth by itself, until a key is pressed. */
  aim(depth: number) {
    this.#aim = Math.max(SURFACE, Math.min(HEIGHT - 2, depth))
  }

  advance(seconds: number, held: ReadonlySet<Key>) {
    if (this.isOver) return
    this.#moveHook(seconds, held)
    this.#untilNext -= seconds
    if (this.#untilNext <= 0) this.#send()
    const pace = 1 + 0.12 * (this.level - 1)
    for (const visitor of this.#visitors) {
      visitor.x += visitor.speed * pace * seconds
      visitor.y += visitor.sinking * pace * seconds
    }
    this.#meet()
    for (const { kind } of this.#visitors.filter(isAway)) if (kind === "bigFish") this.#isDone = true
    this.#visitors = this.#visitors.filter((visitor) => !isAway(visitor))
  }

  #moveHook(seconds: number, held: ReadonlySet<Key>) {
    const way = Number(held.has("down")) - Number(held.has("up"))
    const step = HOOK_SPEED * seconds
    const goal = way !== 0 || this.#aim === undefined ? this.hook.y + way * step : this.#aim
    this.hook.y = Math.max(
      SURFACE,
      Math.min(HEIGHT - 2, this.hook.y + Math.max(-step, Math.min(step, goal - this.hook.y))),
    )
    if (this.hook.y > SURFACE + 1) return
    if (this.#hasFish) {
      this.#caught++
      this.#score += FISH_POINTS
      this.#hasFish = false
    }
    this.#isBaited = true
  }

  #send() {
    const kind = this.#fishSent === SCHOOL ? "bigFish" : this.#pick()
    if (kind === "bigFish" && this.#visitors.some((each) => each.kind === "bigFish")) return
    if (kind === "fish") this.#fishSent++
    if (kind === "bigFish") this.#fishSent++ // only one comes
    const fromLeft = this.#random() < 0.5
    const { width, height } = SIZES[kind]
    const sinks = kind === "barrel" || kind === "boot"
    const speed =
      (kind === "shark" ? 22 : kind === "bigFish" ? 8 : sinks ? 6 : 10 + 6 * this.#random()) * (fromLeft ? 1 : -1)
    const y = sinks ? SURFACE - 2 : SURFACE + 8 + this.#random() * (CRAB_DEPTH - SURFACE - 14)
    this.#visitors.push({
      kind,
      x: fromLeft ? -width / 2 : WIDTH + width / 2,
      y,
      width,
      height,
      speed,
      sinking: sinks ? 9 : 0,
    })
    this.#untilNext = 1.6 - 0.1 * Math.min(this.level, 8) + 0.6 * this.#random()
  }

  #pick(): Swimmer {
    const chances = CHANCES.filter(([kind]) => kind !== "shark" || this.level > 1)
    let roll = this.#random() * chances.reduce((sum, [, chance]) => sum + chance, 0)
    for (const [kind, chance] of chances) if ((roll -= chance) < 0) return kind
    return "fish"
  }

  #meet() {
    if (this.hook.y > CRAB_DEPTH) return this.#loseWorm()
    const met = this.#visitors.find((each) => touches(each, this.hook))
    if (!met) return
    if (met.kind === "worms") this.#worms++
    else if (met.kind === "bigFish") {
      if (!this.#hasFish) return // it only bites a fish
      this.#score += BIG_FISH_POINTS
      this.#hasWon = this.#isDone = true
    } else if (met.kind === "fish") {
      if (!this.#isBaited || this.#hasFish) return // it swims on
      this.#hasFish = true
    } else return this.#loseWorm()
    this.#visitors = this.#visitors.filter((each) => each !== met)
  }

  /** Something took the worm, and any fish with it. A new worm goes on at the surface. */
  #loseWorm() {
    if (!this.#isBaited) return
    this.#worms--
    this.#isBaited = this.#hasFish = false
  }
}
