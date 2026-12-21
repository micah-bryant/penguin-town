import { CHECKERS, type CheckersKind } from "../sim/checkers"
import { other } from "../sim/tableGame"
import { createBoardGame } from "./boardGame"
import { NAMES } from "./tableGame"

const DISC = "M20 5a15 15 0 1 0 .01 0z"
const SHAPES: Record<CheckersKind, string> = {
  man: `${DISC}M20 10a10 10 0 1 0 .01 0z`,
  king: `${DISC}M11 14l5 5 4-8 4 8 5-5-2 13H13z`,
}

/** A game of checkers. */
export const createCheckers = () =>
  createBoardGame({
    game: "checkers",
    help: "Star plays orange, Moon purple. Jump over a piece to capture it. Then jump again, or tap the piece to stop. Kings also go backwards.",
    rules: CHECKERS,
    shapes: SHAPES,
    describe({ position, isOver }) {
      if (isOver) return `${NAMES[other(position.turn)]} wins!`
      const player = NAMES[position.turn]
      if (position.jumper !== undefined) return `${player} can capture again, or stop.`
      return `${player}'s turn.`
    },
  })
