import { COLUMNS, FrostyFour, ROWS } from "../sim/frostyFour"
import { createButton } from "./button"
import { createTableGame, NAMES } from "./tableGame"

/** Four in a line, in a block of ice. */
export function createFrostyFour() {
  const board = document.createElement("div")
  board.className = "ice"
  const columns = Array.from({ length: COLUMNS }, (_, column) => {
    const button = createButton("", () => table.play(column))
    const cells = Array.from({ length: ROWS }, () => document.createElement("span"))
    button.append(...cells.toReversed()) // the bottom row comes last on the page
    board.append(button)
    return { button, cells }
  })

  const draw = (game: FrostyFour) => {
    for (const [column, { button, cells }] of columns.entries()) {
      const tokens = cells.map((cell, row) => {
        const player = game.at({ column, row })
        cell.className = player === undefined ? "" : NAMES[player].toLowerCase()
        cell.classList.toggle(
          "won",
          game.line.some((each) => each.column === column && each.row === row),
        )
        return player === undefined ? [] : [NAMES[player]]
      })
      button.disabled = !game.canDrop(column)
      button.setAttribute("aria-label", `Column ${column + 1}, from the bottom: ${tokens.flat().join(", ") || "empty"}`)
    }
    if (game.winner !== undefined) return `${NAMES[game.winner]} wins!`
    return game.isOver ? "It's a draw." : `${NAMES[game.turn]}'s turn.`
  }

  const table = createTableGame({
    game: "frostyFour",
    className: "frosty-four",
    rules: "Four in a line wins.",
    begin: (first) => new FrostyFour(first),
    board,
    draw,
    apply: (game, column: number) => game.drop(column),
    isMove: (value): value is number => Number.isInteger(value),
  })
  return table
}
