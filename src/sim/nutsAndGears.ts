import type { ArcadeGame, Key } from "./arcade"

export const COLUMNS = 7
export const ROWS = 8

const START_ROWS = 4
/** A sum is made of at most this many of the parts on the board. */
const MOST_PARTS = 4

export interface Cell {
  column: number
  /** 0 is at the bottom. */
  row: number
}

interface Part {
  nuts: number
  isPicked: boolean
}

/**
 * Pick parts whose nuts add up to the number on show, like the original's Bits & Bolts. They go, and a board without
 * parts brings the next level. Too many nuts or too slow, and a row of parts comes; a pile that is too high ends it.
 */
export class NutsAndGears implements ArcadeGame {
  readonly #random: () => number
  readonly #piles: Part[][] = Array.from({ length: COLUMNS }, () => [])
  /** The part that the keys point at. */
  readonly cursor: Cell = { column: Math.floor(COLUMNS / 2), row: 0 }
  #target = 0
  #level = 1
  #score = 0
  #untilRow = 0
  #isOver = false

  constructor(random: () => number = Math.random) {
    this.#random = random
    this.#fill()
  }

  get piles(): readonly (readonly Part[])[] {
    return this.#piles
  }
  get target() {
    return this.#target
  }
  /** How many nuts the player has picked so far. */
  get sum() {
    return this.#picked.reduce((sum, { nuts }) => sum + nuts, 0)
  }
  get level() {
    return this.#level
  }
  get score() {
    return this.#score
  }
  get isOver() {
    return this.#isOver
  }
  /** How much of the time until the next row is left, from 1 to 0. */
  get timeLeft() {
    return Math.min(1, this.#untilRow / this.#rowTime) // a new level shortens the time
  }

  advance(seconds: number) {
    if (this.isOver) return
    this.#untilRow -= seconds
    if (this.#untilRow <= 0) this.#addRow()
  }

  press(key: Key) {
    if (key === "fire") return this.pick(this.cursor)
    const { column, row } = this.cursor
    if (key === "left" || key === "right")
      this.cursor.column = Math.max(0, Math.min(COLUMNS - 1, column + (key === "right" ? 1 : -1)))
    else this.cursor.row = Math.max(0, Math.min(ROWS - 1, row + (key === "up" ? 1 : -1)))
  }

  /** Picks a part, or puts it back. With too many nuts, everything goes back and another row comes. */
  pick({ column, row }: Cell) {
    const part = this.#piles[column]?.[row]
    if (!part || this.isOver) return
    part.isPicked = !part.isPicked
    if (this.sum < this.#target) return
    if (this.sum > this.#target) {
      for (const each of this.#picked) each.isPicked = false
      return this.#addRow()
    }
    this.#score += 10 * this.#target
    for (const [i, pile] of this.#piles.entries()) this.#piles[i] = pile.filter(({ isPicked }) => !isPicked)
    if (this.#piles.flat().length > 0) return this.#chooseTarget()
    this.#level++
    this.#fill()
  }

  get #picked() {
    return this.#piles.flat().filter(({ isPicked }) => isPicked)
  }

  get #rowTime() {
    return Math.max(5, 15 - this.level)
  }

  /** A number from 1 up to the given one. */
  #roll(most: number) {
    return 1 + Math.floor(this.#random() * most)
  }

  /** Starts a level with a few rows of parts. */
  #fill() {
    for (let row = 0; row < START_ROWS; row++) this.#addRow()
    this.#chooseTarget()
  }

  /** Drops one more part on every pile. */
  #addRow() {
    this.#untilRow = this.#rowTime
    if (this.#piles.some((pile) => pile.length === ROWS)) {
      this.#isOver = true
      return
    }
    for (const pile of this.#piles) pile.push({ nuts: this.#roll(Math.min(6, 2 + this.level)), isPicked: false })
  }

  /** Adds up some parts that are there, so that there is always a way. */
  #chooseTarget() {
    const parts = this.#piles.flat()
    const count = Math.min(parts.length, 1 + this.#roll(Math.min(MOST_PARTS, 1 + this.level) - 1))
    this.#target = 0
    for (let i = 0; i < count; i++) this.#target += parts.splice(this.#roll(parts.length) - 1, 1)[0]!.nuts
  }
}
