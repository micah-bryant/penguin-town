import { type ArcadeGame, type Box, type Key, touches } from "./arcade"

// The rules follow Dave Kerr's Space Invaders, https://github.com/dwmkerr/spaceinvaders (MIT license).

export const WIDTH = 100
export const HEIGHT = 120

const FILES = 8
const RANKS = 4
const SPACING = { x: 10, y: 9 }
const INVADER = { width: 7, height: 6 }
const DROP = 4
const START_LIVES = 3
/** Units per second. */
const SPEED = { player: 50, snowball: 100, icicle: 35, invaders: 7 }
/** Seconds between two throws, and without harm after being hit. */
const RELOAD = 0.45
const SAFE_TIME = 1.5
/** How often each invader in front drops an icicle, per second. */
const DROP_RATE = 0.06

interface Invader extends Box {
  file: number
  rank: number
}

/** Invaders march from side to side and come closer. The player throws snowballs, and they drop icicles. */
export class SnowInvaders implements ArcadeGame {
  readonly player: Box = { x: WIDTH / 2, y: HEIGHT - 8, width: 8, height: 8 }
  readonly #random: () => number
  #invaders: Invader[] = []
  #snowballs: Box[] = []
  #icicles: Box[] = []
  #direction = 1
  #reload = 0
  #safe = 0
  #lives = START_LIVES
  #level = 0
  #score = 0

  constructor(random: () => number = Math.random) {
    this.#random = random
    this.#nextLevel()
  }

  get invaders(): readonly Invader[] {
    return this.#invaders
  }
  get snowballs(): readonly Box[] {
    return this.#snowballs
  }
  get icicles(): readonly Box[] {
    return this.#icicles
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
  get isOver() {
    return this.#lives === 0
  }
  /** Was just hit, and can't be hit again yet. */
  get isSafe() {
    return this.#safe > 0
  }

  press() {} // holding a key is enough

  advance(seconds: number, held: ReadonlySet<Key>) {
    if (this.isOver) return
    this.#movePlayer(seconds, held)
    for (const ball of this.#snowballs) ball.y -= SPEED.snowball * seconds
    for (const icicle of this.#icicles) icicle.y += (SPEED.icicle + 3 * this.#level) * seconds
    this.#march(seconds)
    this.#dropIcicles(seconds)
    this.#hit()
    this.#snowballs = this.#snowballs.filter(({ y }) => y > 0)
    this.#icicles = this.#icicles.filter(({ y }) => y < HEIGHT)
    if (this.#invaders.length === 0) this.#nextLevel()
  }

  #nextLevel() {
    this.#level++
    this.#direction = 1
    this.#snowballs = []
    this.#icicles = []
    this.#invaders = Array.from({ length: RANKS * FILES }, (_, i) => {
      const [rank, file] = [Math.floor(i / FILES), i % FILES]
      return { rank, file, x: 10 + file * SPACING.x, y: 12 + rank * SPACING.y, ...INVADER }
    })
  }

  #movePlayer(seconds: number, held: ReadonlySet<Key>) {
    const way = Number(held.has("right")) - Number(held.has("left"))
    const margin = this.player.width / 2
    this.player.x = Math.max(margin, Math.min(WIDTH - margin, this.player.x + way * SPEED.player * seconds))
    this.#reload = Math.max(0, this.#reload - seconds)
    this.#safe = Math.max(0, this.#safe - seconds)
    if (!held.has("fire") || this.#reload > 0) return
    this.#snowballs.push({ x: this.player.x, y: this.player.y - 5, width: 2, height: 2 })
    this.#reload = RELOAD
  }

  /** The fewer are left, the faster they go. */
  #march(seconds: number) {
    const gone = 1 - this.#invaders.length / (RANKS * FILES)
    const move = this.#direction * SPEED.invaders * (1 + 0.25 * (this.#level - 1)) * (1 + 3 * gone) * seconds
    const isAtEdge = this.#invaders.some(({ x, width }) => Math.abs(x + move - WIDTH / 2) > (WIDTH - width) / 2)
    if (isAtEdge) this.#direction *= -1
    for (const invader of this.#invaders) {
      if (isAtEdge) invader.y += DROP
      else invader.x += move
    }
    if (this.#invaders.some(({ y, height }) => y + height / 2 > this.player.y - this.player.height / 2)) this.#lives = 0
  }

  #dropIcicles(seconds: number) {
    const inFront = new Map(this.#invaders.map((invader) => [invader.file, invader])) // the last of a file wins
    for (const { x, y } of inFront.values())
      if (this.#random() < DROP_RATE * (1 + 0.2 * this.#level) * seconds)
        this.#icicles.push({ x, y: y + 4, width: 1.5, height: 4 })
  }

  #hit() {
    for (const ball of this.#snowballs) {
      const invader = this.#invaders.find((each) => touches(each, ball))
      if (!invader) continue
      this.#invaders = this.#invaders.filter((each) => each !== invader)
      this.#snowballs = this.#snowballs.filter((each) => each !== ball)
      this.#score += 10 * (RANKS - invader.rank)
    }
    if (this.isSafe || this.isOver || !this.#icicles.some((icicle) => touches(icicle, this.player))) return
    this.#lives--
    this.#icicles = []
    this.#safe = SAFE_TIME
  }
}
