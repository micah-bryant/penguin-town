import { columnOf, farRow, forward, type Piece, type Position, rowOf, type Rules, SIDE, step } from "./boardGame"
import { other, type Player } from "./tableGame"

export type ChessKind = "pawn" | "knight" | "bishop" | "rook" | "queen" | "king"

export interface ChessPosition extends Position<ChessKind> {
  /** The corners and the kings' squares that nothing has moved from or to yet, for castling. */
  untouched: ReadonlySet<number>
  /** The square a pawn has just jumped over, where another pawn can still capture it. */
  passed?: number
}

type Squares = ChessPosition["squares"]

const BACK_ROW: ChessKind[] = ["rook", "knight", "bishop", "queen", "king", "bishop", "knight", "rook"]
const KING_COLUMN = BACK_ROW.indexOf("king")

// How many columns and rows each step goes.
const STRAIGHT = [
  [1, 0],
  [0, 1],
  [-1, 0],
  [0, -1],
] as const
const DIAGONAL = [
  [1, 1],
  [-1, 1],
  [-1, -1],
  [1, -1],
] as const
const LEAPS = [
  [1, 2],
  [2, 1],
  [2, -1],
  [1, -2],
  [-1, -2],
  [-2, -1],
  [-2, 1],
  [-1, 2],
] as const
const WAYS: Record<Exclude<ChessKind, "pawn">, readonly (readonly [number, number])[]> = {
  knight: LEAPS,
  bishop: DIAGONAL,
  rook: STRAIGHT,
  queen: [...STRAIGHT, ...DIAGONAL],
  king: [...STRAIGHT, ...DIAGONAL],
}

/** The squares a piece attacks, up to and including the first piece in its way. */
function attacks(squares: Squares, from: number): number[] {
  const { player, kind } = squares[from]!
  if (kind === "pawn") return [-1, 1].flatMap((right) => step(from, right, forward(player)) ?? [])
  return WAYS[kind].flatMap(([right, up]) => {
    const found: number[] = []
    let to = step(from, right, up)
    while (to !== undefined) {
      found.push(to)
      to = squares[to] || kind === "knight" || kind === "king" ? undefined : step(to, right, up)
    }
    return found
  })
}

const isAttacked = (squares: Squares, target: number, by: Player) =>
  squares.some((piece, from) => piece?.player === by && attacks(squares, from).includes(target))

const isInCheck = (squares: Squares, player: Player) =>
  isAttacked(
    squares,
    squares.findIndex((piece) => piece?.kind === "king" && piece.player === player),
    other(player),
  )

/** Whether the player whose turn it is has to save the king. */
export const isCheck = ({ squares, turn }: ChessPosition) => isInCheck(squares, turn)

function pawnMoves({ squares, passed }: ChessPosition, from: number): number[] {
  const { player } = squares[from]!
  const up = forward(player)
  const moves = attacks(squares, from).filter((to) => squares[to]?.player === other(player) || to === passed)
  const next = step(from, 0, up)!
  if (squares[next]) return moves
  moves.push(next)
  const isFirstMove = rowOf(from) === farRow(other(player)) + up
  if (isFirstMove && !squares[next + up * SIDE]) moves.push(next + up * SIDE)
  return moves
}

/** Where the king may castle to. The other rules see to it that the last square isn't attacked. */
function castling({ squares, untouched }: ChessPosition, king: number): number[] {
  const { player } = squares[king]!
  if (!untouched.has(king) || isInCheck(squares, player)) return []
  return [-1, 1].flatMap((way) => {
    const corner = king - KING_COLUMN + (way === 1 ? SIDE - 1 : 0)
    if (!untouched.has(corner) || isAttacked(squares, king + way, other(player))) return []
    for (let between = king + way; between !== corner; between += way) if (squares[between]) return []
    return [king + 2 * way]
  })
}

/** Where a piece may go, except that the king could still be in check afterwards. */
function roughMoves(position: ChessPosition, from: number): number[] {
  const { squares } = position
  const { player, kind } = squares[from]!
  if (kind === "pawn") return pawnMoves(position, from)
  const moves = attacks(squares, from).filter((to) => squares[to]?.player !== player)
  return kind === "king" ? [...moves, ...castling(position, from)] : moves
}

/** Two kings can't win with only one knight or bishop between them. */
function canAnyoneWin(squares: Squares): boolean {
  const kinds = squares.flatMap((piece) => (piece && piece.kind !== "king" ? piece.kind : []))
  return kinds.length > 1 || kinds.some((kind) => kind !== "knight" && kind !== "bishop")
}

/** Who has won a game that is over, or undefined if it is a draw. */
export const chessWinner = (position: ChessPosition): Player | undefined =>
  canAnyoneWin(position.squares) && isCheck(position) ? other(position.turn) : undefined

/** Chess, except that a pawn that gets across always becomes a queen, and players agree on most draws themselves. */
export const CHESS: Rules<ChessPosition> = {
  start(turn) {
    const squares = Array.from({ length: SIDE * SIDE }, (_, square): Piece<ChessKind> | undefined => {
      const row = rowOf(square)
      const player = row < SIDE / 2 ? 0 : 1
      if (row === farRow(other(player))) return { player, kind: BACK_ROW[columnOf(square)]! }
      return row === farRow(other(player)) + forward(player) ? { player, kind: "pawn" } : undefined
    })
    const untouched = [0, KING_COLUMN, SIDE - 1].flatMap((column) => [column, column + SIDE * (SIDE - 1)])
    return { squares, turn, untouched: new Set(untouched) }
  },

  moves(position) {
    const { squares, turn } = position
    const isDrawn = !canAnyoneWin(squares)
    return squares.map((piece, from) =>
      isDrawn || piece?.player !== turn
        ? []
        : roughMoves(position, from).filter((to) => !isInCheck(CHESS.after(position, from, to).squares, turn)),
    )
  },

  after({ squares: before, turn, untouched: untouchedBefore, passed }, from, to) {
    const squares = [...before]
    const { player, kind } = squares[from]!
    const isPawn = kind === "pawn"
    squares[from] = undefined
    squares[to] = isPawn && rowOf(to) === farRow(player) ? { player, kind: "queen" } : { player, kind }
    if (isPawn && to === passed) squares[to - forward(player) * SIDE] = undefined
    if (kind === "king" && Math.abs(to - from) === 2) {
      const corner = to > from ? from - KING_COLUMN + SIDE - 1 : from - KING_COLUMN
      squares[(from + to) / 2] = squares[corner]
      squares[corner] = undefined
    }
    const untouched = new Set(untouchedBefore)
    untouched.delete(from)
    untouched.delete(to)
    const isDouble = isPawn && Math.abs(to - from) === 2 * SIDE
    return { squares, turn: other(turn), untouched, ...(isDouble && { passed: (from + to) / 2 }) }
  },
}
