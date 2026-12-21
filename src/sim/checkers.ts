import { farRow, forward, type Piece, type Position, rowOf, type Rules, SIDE, step } from "./boardGame"
import { other, type Player } from "./tableGame"

export type CheckersKind = "man" | "king"

export interface CheckersPosition extends Position<CheckersKind> {
  /** The piece that has just captured, if it can capture again: it may, or stop. */
  jumper?: number
}

/** Rows of pieces that each player starts with. */
const FILLED_ROWS = 3

/** Where a piece can go: one square diagonally, or two to capture. Only kings go backwards. */
function reach({ squares }: CheckersPosition, from: number, distance: 1 | 2): number[] {
  const { player, kind } = squares[from]!
  const ahead = forward(player)
  return (kind === "king" ? [ahead, -ahead] : [ahead]).flatMap((up) =>
    [-1, 1].flatMap((right) => {
      const to = step(from, right * distance, up * distance)
      if (to === undefined || squares[to]) return []
      const isCapture = squares[step(from, right, up)!]?.player === other(player)
      return distance === 1 || isCapture ? [to] : []
    }),
  )
}

/**
 * Checkers as many play it at home, as in the mode of github.com/ThePepi1/Checkers that doesn't force captures: a
 * capture is never a must, and a piece that has captured may capture again or stop. Otherwise as American checkers:
 * who can't move loses.
 */
export const CHECKERS: Rules<CheckersPosition> = {
  start(turn: Player) {
    const squares = Array.from({ length: SIDE * SIDE }, (_, square): Piece<CheckersKind> | undefined => {
      const row = rowOf(square)
      if ((row + square) % 2 !== 0) return undefined
      if (row < FILLED_ROWS) return { player: 0, kind: "man" }
      return row >= SIDE - FILLED_ROWS ? { player: 1, kind: "man" } : undefined
    })
    return { squares, turn }
  },

  moves(position) {
    const { squares, turn, jumper } = position
    return squares.map((piece, square) => {
      if (jumper !== undefined) return square === jumper ? reach(position, square, 2).concat(square) : [] // or stops there
      return piece?.player === turn ? reach(position, square, 1).concat(reach(position, square, 2)) : []
    })
  },

  /** A move from a square to itself ends a chain of captures. */
  after({ squares: before, turn }, from, to) {
    if (from === to) return { squares: before, turn: other(turn) }
    const squares = [...before]
    const { player, kind } = squares[from]!
    const isCrowned = kind === "man" && rowOf(to) === farRow(player)
    squares[from] = undefined
    squares[to] = isCrowned ? { player, kind: "king" } : { player, kind }
    const isCapture = Math.abs(rowOf(to) - rowOf(from)) === 2
    if (isCapture) squares[(from + to) / 2] = undefined
    const jumped = { squares, turn, jumper: to }
    return isCapture && !isCrowned && reach(jumped, to, 2).length > 0 ? jumped : { squares, turn: other(turn) }
  },
}
