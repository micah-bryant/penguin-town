import type { ArcadeGame, Key } from "./arcade"
import { COLD_FEET_LEVELS } from "./coldFeetLevels"

/**
 * What can be on a tile, as written in the levels: # wall, . ice, o thick ice that holds twice, k ice with a key,
 * L a lock, E the exit, and ~ water where ice was.
 */
type Tile = "#" | "." | "o" | "k" | "L" | "E" | "~"

const WAYS = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] } as const

/** Seconds between steps while a key is held. */
const STEP_TIME = 0.16
/** A moment without steps at the start of a level, in case a key is still held. */
const START_TIME = 0.5
const PER_TILE = 5
/** For melting every tile of a level. */
const ALL_MELTED = 100

/** A warm little pet melts the ice it walks on. Get it to the exit, and melt as much as possible on the way. */
export class ColdFeet implements ArcadeGame {
  #levelIndex = 0
  #tiles: Tile[][] = []
  #at = { x: 0, y: 0 }
  #keys = 0
  #melted = 0
  #scoreBefore = 0
  #untilStep = 0
  #isOver = false

  constructor() {
    this.#start()
  }

  get tiles(): readonly (readonly Tile[])[] {
    return this.#tiles
  }
  get at(): Readonly<{ x: number; y: number }> {
    return this.#at
  }
  get keys() {
    return this.#keys
  }
  get level() {
    return this.#levelIndex + 1
  }
  get score() {
    return this.#scoreBefore + this.#melted * PER_TILE
  }
  get isOver() {
    return this.#isOver
  }
  get isStuck() {
    return !this.isOver && Object.values(WAYS).every(([x, y]) => !this.#canEnter(this.#at.x + x, this.#at.y + y))
  }

  advance(seconds: number, held: ReadonlySet<Key>) {
    this.#untilStep -= seconds
    const key = Array.from(held).findLast((each) => each !== "fire") // the newest, if there are several
    if (key && this.#untilStep <= 0) this.press(key)
  }

  /** Takes a step, or starts the level again. */
  press(key: Key) {
    if (this.isOver) return
    if (key === "fire") return this.#start()
    const [x, y] = [this.#at.x + WAYS[key][0], this.#at.y + WAYS[key][1]]
    if (!this.#canEnter(x, y)) return
    this.#untilStep = STEP_TIME
    this.#melt()
    this.#at = { x, y }
    const row = this.#tiles[y]!
    if (row[x] === "k") this.#keys++
    if (row[x] === "L") this.#keys--
    if (row[x] === "E") this.#finish()
    else if (row[x] !== "o") row[x] = "."
  }

  #start() {
    const rows = COLD_FEET_LEVELS[this.#levelIndex]!
    this.#tiles = rows.map((row) => Array.from(row.replace("S", "."), (letter) => letter as Tile))
    const y = rows.findIndex((row) => row.includes("S"))
    this.#at = { x: rows[y]!.indexOf("S"), y }
    this.#keys = 0
    this.#melted = 0
    this.#untilStep = START_TIME
  }

  #canEnter(x: number, y: number): boolean {
    const tile = this.#tiles[y]?.[x] ?? "#"
    return tile === "L" ? this.#keys > 0 : tile !== "#" && tile !== "~"
  }

  /** Melts the tile that the pet is leaving, or makes it thinner. */
  #melt() {
    const row = this.#tiles[this.#at.y]!
    row[this.#at.x] = row[this.#at.x] === "o" ? "." : "~"
    this.#melted++
  }

  #finish() {
    const isAllMelted = this.#tiles.flat().every((tile) => "#~E".includes(tile))
    this.#scoreBefore = this.score + (isAllMelted ? ALL_MELTED : 0)
    this.#melted = 0
    if (this.#levelIndex + 1 === COLD_FEET_LEVELS.length) this.#isOver = true
    else {
      this.#levelIndex++
      this.#start()
    }
  }
}
