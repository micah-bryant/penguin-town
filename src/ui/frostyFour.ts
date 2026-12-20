import { COLUMNS, FrostyFour, type Player, ROWS } from "../sim/frostyFour"
import { createButton } from "./button"
import { createDialog } from "./dialog"

const NAMES = ["Star", "Moon"] as const

/** The table game for two players who share one device. Returns a function that opens it. */
export function createFrostyFour(): () => void {
  let first: Player = 0
  let game = new FrostyFour(first)

  const { dialog, title } = createDialog("panel frosty-four", "frosty-four-title")
  title.textContent = "Frosty Four"
  const status = document.createElement("p")
  status.setAttribute("role", "status")

  const board = document.createElement("div")
  board.className = "ice"
  const columns = Array.from({ length: COLUMNS }, (_, column) => {
    const button = createButton("", () => {
      game.drop(column)
      show()
    })
    const cells = Array.from({ length: ROWS }, () => document.createElement("span"))
    button.append(...cells.toReversed()) // the bottom row comes last on the page
    board.append(button)
    return { button, cells }
  })

  const undo = createButton("Undo", () => {
    game.undo()
    show()
  })
  const again = createButton("New game", () => {
    first = first === 0 ? 1 : 0 // the other player starts this time
    game = new FrostyFour(first)
    show()
  })
  const actions = document.createElement("div")
  actions.className = "actions"
  actions.append(
    undo,
    again,
    createButton("Close", () => dialog.close()),
  )
  const side = document.createElement("div")
  side.append(title, status, actions)
  dialog.append(board, side)

  function show() {
    const { winner, isDraw, turn } = game
    if (winner !== undefined) status.textContent = `${NAMES[winner]} wins!`
    else status.textContent = isDraw ? "It's a draw." : `${NAMES[turn]}'s turn. Four in a line wins.`
    undo.disabled = !game.canUndo
    again.classList.toggle("primary", winner !== undefined || isDraw)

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
    // The button that was pressed may just have been turned off, and then the keyboard would go to the island.
    const pressed = document.activeElement
    if (pressed instanceof HTMLButtonElement && pressed.disabled)
      (columns.find(({ button }) => !button.disabled)?.button ?? again).focus()
  }

  // Holding Enter presses a button again and again, which could go on to clear a game that was just won.
  dialog.addEventListener("keydown", (event) => {
    if (event.repeat && event.key === "Enter") event.preventDefault()
  })

  show()
  return () => dialog.showModal()
}
