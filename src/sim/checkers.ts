import { farRow, forward, type Piece, type Position, rowOf, type Rules, SIDE, step } from "./boardGame"
import { other, type Player } from "./tableGame"

export type CheckersKind = "man" | "king"

export interface CheckersPosition extends Position<CheckersKind> {
  /** The piece that has just captured and has to go on, if it can capture again. */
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

/** Where every piece of the player whose turn it is can go, counting only captures or only single steps. */
const reachAll = (position: CheckersPosition, distance: 1 | 2): number[][] =>
  position.squares.map((piece, square) => {
    const mayMove = piece?.player === position.turn && (position.jumper ?? square) === square
    return mayMove ? reach(position, square, distance) : []
  })

const hasAny = (moves: number[][]) => moves.some((targets) => targets.length > 0)

/** Whether the player whose turn it is can capture, and so has to. */
export const mustCapture = (position: CheckersPosition) => hasAny(reachAll(position, 2))

/** American checkers: captures are a must, and who can't move loses. */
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
    const captures = reachAll(position, 2)
    return hasAny(captures) ? captures : reachAll(position, 1)
  },

  after({ squares: before, turn }, from, to) {
    const squares = [...before]
    const { player, kind } = squares[from]!
    const isCrowned = kind === "man" && rowOf(to) === farRow(player)
    squares[from] = undefined
    squares[to] = isCrowned ? { player, kind: "king" } : { player, kind }
    const isCapture = Math.abs(rowOf(to) - rowOf(from)) === 2
    if (isCapture) squares[(from + to) / 2] = undefined
    const jumped = { squares, turn, jumper: to }
    return isCapture && !isCrowned && mustCapture(jumped) ? jumped : { squares, turn: other(turn) }
  },
}
