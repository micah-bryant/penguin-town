import { CHESS, type ChessKind, chessWinner, isCheck } from "../sim/chess"
import { createBoardGame } from "./boardGame"
import { NAMES } from "./tableGame"

const SHAPES: Record<ChessKind, string> = {
  pawn: "M20 8a5 5 0 0 1 3 9c2 1 3 2 3 3h-2c0 5 2 8 6 11v4H10v-4c4-3 6-6 6-11h-2c0-1 1-2 3-3a5 5 0 0 1 3-9z",
  rook: "M10 7h5v4h3V7h4v4h3V7h5v8l-4 3v10l4 4v3H10v-3l4-4V18l-4-3z",
  knight: "M13 35v-4c0-5 8-7 8-12l-5 2-3 3-4-2c0-4 3-7 5-10l1-5 4 3c8 0 12 7 12 14 0 4-1 7-1 7v2zM17 13h.1",
  bishop:
    "M20 4a2.5 2.5 0 0 1 1.8 4.3C26 11 28 15 28 18c0 3-2 5-4 6h2v3h-2c0 2 2 3 5 4v4H11v-4c3-1 5-2 5-4h-2v-3h2" +
    "c-2-1-4-3-4-6 0-3 2-7 6.2-9.7A2.5 2.5 0 0 1 20 4zM20 13v8M16.5 17h7",
  queen: "M7 11l7 8 1-13 5 11 5-11 1 13 7-8-4 17v3l2 2v2H9v-2l2-2v-3zM11 28h18",
  king: "M18.5 3h3v3h3v3h-3v3c4-2 11-1 11 5 0 4-3 7-5 9v3l2 2v4H10.5v-4l2-2v-3c-2-2-5-5-5-9 0-6 7-7 11-5v-3h-3V6h3zM13 26h14",
}

/** Returns a function that opens a game of chess. */
export const createChess = () =>
  createBoardGame({
    game: "chess",
    help: "Star plays orange, Moon purple. Tap a piece, then where it goes. A pawn that gets across becomes a queen.",
    rules: CHESS,
    shapes: SHAPES,
    describe({ position, isOver }) {
      const player = NAMES[position.turn]
      if (isOver) {
        const winner = chessWinner(position)
        return winner === undefined ? "It's a draw." : `Checkmate! ${NAMES[winner]} wins!`
      }
      return isCheck(position) ? `${player} is in check.` : `${player}'s turn.`
    },
  })
