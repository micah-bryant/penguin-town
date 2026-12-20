export const COLUMNS = 7
export const ROWS = 6
const TO_WIN = 4

/** The player with the star tokens, or the one with the moons. */
export type Player = 0 | 1

/** A place in the block of ice. Row 0 is at the bottom. */
export interface Cell {
  column: number
  row: number
}

const other = (player: Player): Player => (player === 0 ? 1 : 0)

/** One game of Frosty Four: players take turns dropping a token, and four in a line win. */
export class FrostyFour {
  readonly #first: Player
  readonly #columns: Player[][] = Array.from({ length: COLUMNS }, () => [])
  readonly #moves: number[] = []
  #line: readonly Cell[] = []

  constructor(first: Player = 0) {
    this.#first = first
  }

  /** Who drops the next token. Once somebody has won, the player who lost. */
  get turn(): Player {
    return this.#moves.length % 2 === 0 ? this.#first : other(this.#first)
  }

  /** The cells that won the game, or none. */
  get line(): readonly Cell[] {
    return this.#line
  }

  get winner(): Player | undefined {
    return this.#line.length > 0 ? other(this.turn) : undefined
  }

  get isDraw(): boolean {
    return this.#moves.length === COLUMNS * ROWS && this.#line.length === 0
  }

  get canUndo(): boolean {
    return this.#moves.length > 0
  }

  at({ column, row }: Cell): Player | undefined {
    return this.#columns[column]?.[row]
  }

  canDrop(column: number): boolean {
    const tokens = this.#columns[column]
    return tokens !== undefined && tokens.length < ROWS && this.#line.length === 0
  }

  /** Ignores a move that isn't allowed. */
  drop(column: number) {
    if (!this.canDrop(column)) return
    const tokens = this.#columns[column]!
    tokens.push(this.turn)
    this.#line = this.#lineThrough({ column, row: tokens.length - 1 })
    this.#moves.push(column)
  }

  undo() {
    const column = this.#moves.pop()
    if (column === undefined) return
    this.#columns[column]!.pop()
    this.#line = []
  }

  /** Every cell of the winning lines through one cell, or none. */
  #lineThrough(cell: Cell): Cell[] {
    const player = this.at(cell)
    const directions = [
      [1, 0],
      [0, 1],
      [1, 1],
      [1, -1],
    ] as const
    const found = directions.flatMap(([right, up]) => {
      const cells: Cell[] = []
      for (const way of [1, -1]) {
        let { column, row } = cell
        while (this.at({ column: (column += right * way), row: (row += up * way) }) === player)
          cells.push({ column, row })
      }
      return cells.length + 1 >= TO_WIN ? cells : []
    })
    return found.length > 0 ? [cell, ...found] : []
  }
}
