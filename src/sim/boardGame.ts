import type { Player, TableGame } from "./tableGame"

/** Squares along each side of the board. */
export const SIDE = 8

// Squares have numbers: 0 is in the corner at the bottom left, 7 at the bottom right and 63 at the top right.
export const columnOf = (square: number) => square % SIDE
export const rowOf = (square: number) => Math.floor(square / SIDE)

/** The square some columns and rows away, or undefined if that is off the board. */
export function step(square: number, columns: number, rows: number): number | undefined {
  const column = columnOf(square) + columns
  const row = rowOf(square) + rows
  return column >= 0 && column < SIDE && row >= 0 && row < SIDE ? row * SIDE + column : undefined
}

/** The first player starts at the bottom and goes up the board, the second comes down. */
export const forward = (player: Player) => (player === 0 ? 1 : -1)

/** The row where a player's pieces go no further. */
export const farRow = (player: Player) => (player === 0 ? SIDE - 1 : 0)

export interface Piece<Kind extends string> {
  player: Player
  kind: Kind
}

/** How things stand between two moves. Never changed: a move makes a new one. */
export interface Position<Kind extends string> {
  squares: readonly (Piece<Kind> | undefined)[]
  turn: Player
}

export interface Rules<P> {
  start(first: Player): P
  /** For each square, where the piece on it may go. All empty once the game is over. */
  moves(position: P): number[][]
  /** Makes a move that is allowed. */
  after(position: P, from: number, to: number): P
}

export interface Move {
  from: number
  to: number
}

/** A game in which two players move pieces over a board with 64 squares. */
export class BoardGame<Kind extends string, P extends Position<Kind>> implements TableGame {
  readonly #rules: Rules<P>
  readonly #before: P[] = []
  #position: P
  #moves: number[][]

  constructor(rules: Rules<P>, first: Player) {
    this.#rules = rules
    this.#position = rules.start(first)
    this.#moves = rules.moves(this.#position)
  }

  get position(): P {
    return this.#position
  }

  get turn(): Player {
    return this.#position.turn
  }

  get isOver(): boolean {
    return this.#moves.every((targets) => targets.length === 0)
  }

  get canUndo(): boolean {
    return this.#before.length > 0
  }

  /** Where the piece on a square may go now. */
  movesFrom(square: number): readonly number[] {
    return this.#moves[square] ?? []
  }

  /** Ignores a move that isn't allowed. */
  move({ from, to }: Move) {
    if (!this.movesFrom(from).includes(to)) return
    this.#before.push(this.#position)
    this.#show(this.#rules.after(this.#position, from, to))
  }

  undo() {
    const position = this.#before.pop()
    if (position) this.#show(position)
  }

  #show(position: P) {
    this.#position = position
    this.#moves = this.#rules.moves(position)
  }
}
