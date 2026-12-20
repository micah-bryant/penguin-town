import { other, type Player, type TableGame } from "./tableGame"

/** Cups on each player's side. */
export const CUPS = 6
const BEANS_PER_CUP = 4
/** The holes around the board: one player's cups and store, and then the other's. */
const HOLES = 2 * (CUPS + 1)

/** A player's store, where their beans are safe. */
export const storeOf = (player: Player) => (player === 0 ? CUPS : HOLES - 1)

/** A player's cups, in the order that beans go around. */
export const cupsOf = (player: Player) => Array.from({ length: CUPS }, (_, i) => player * (CUPS + 1) + i)

/** The cup on the other side of the board. */
export const across = (cup: number) => 2 * CUPS - cup

const PLAYERS: readonly Player[] = [0, 1]

const isSideEmpty = (beans: readonly number[], player: Player) => cupsOf(player).every((cup) => beans[cup] === 0)

/** How a turn went. */
export interface Turn {
  player: Player
  /** The holes that got a bean, in order. */
  sown: number[]
  /** How many beans it took from the cup across. The last bean sown goes with them, but isn't counted. */
  captured: number
}

interface Position {
  beans: readonly number[]
  turn: Player
  last: Turn | undefined
}

/**
 * One game of Mancala. Players take turns sowing the beans of one of their cups, one by one around the board.
 * Ending in their own store gives another turn. Ending in an empty cup of their own captures the beans across.
 * Once one side is empty, the other player stores what is left on theirs, and the game is over.
 */
export class Mancala implements TableGame {
  #now: Position
  readonly #before: Position[] = []

  constructor(first: Player = 0) {
    const beans = Array<number>(HOLES).fill(BEANS_PER_CUP)
    for (const player of PLAYERS) beans[storeOf(player)] = 0
    this.#now = { beans, turn: first, last: undefined }
  }

  get turn(): Player {
    return this.#now.turn
  }

  get last(): Turn | undefined {
    return this.#now.last
  }

  get isOver(): boolean {
    return PLAYERS.every((player) => isSideEmpty(this.#now.beans, player))
  }

  get canUndo(): boolean {
    return this.#before.length > 0
  }

  beansIn(hole: number): number {
    return this.#now.beans[hole]!
  }

  canSow(cup: number): boolean {
    return !this.isOver && cupsOf(this.turn).includes(cup) && this.beansIn(cup) > 0
  }

  /** Ignores a move that isn't allowed. */
  sow(cup: number) {
    if (!this.canSow(cup)) return
    const player = this.turn
    const beans = [...this.#now.beans]
    const sown: number[] = []
    let hole = cup
    while (sown.length < beans[cup]!) {
      hole = (hole + 1) % HOLES
      if (hole !== storeOf(other(player))) sown.push(hole) // nobody gives beans away
    }
    beans[cup] = 0
    for (const each of sown) beans[each]!++

    let captured = 0
    if (cupsOf(player).includes(hole) && beans[hole] === 1 && beans[across(hole)]! > 0) {
      captured = beans[across(hole)]!
      beans[storeOf(player)]! += captured + 1
      beans[across(hole)] = beans[hole] = 0
    }
    if (PLAYERS.some((each) => isSideEmpty(beans, each)))
      for (const each of PLAYERS)
        for (const left of cupsOf(each)) {
          beans[storeOf(each)]! += beans[left]!
          beans[left] = 0
        }
    this.#before.push(this.#now)
    const turn = hole === storeOf(player) ? player : other(player)
    this.#now = { beans, turn, last: { player, sown, captured } }
  }

  undo() {
    this.#now = this.#before.pop() ?? this.#now
  }
}
