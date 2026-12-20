import { other, type Player, type TableGame } from "../sim/tableGame"
import { createButton } from "./button"
import { createDialog } from "./dialog"

/** What the two players of every table game are called. */
export const NAMES = ["Star", "Moon"] as const

/** Whether the player asked their device for less movement. */
export const isStill = () => matchMedia("(prefers-reduced-motion: reduce)").matches

interface Parts<Game> {
  name: string
  className: string
  /** A short reminder, below the status. */
  rules: string
  begin(first: Player): Game
  /** Holds the buttons to play with. */
  board: HTMLElement
  /** Brings the board up to date. Returns what to tell the players. */
  draw(game: Game): string
}

/** A dialog with a table game for two players who share one device. `play` makes a move and shows it. */
export function createTableGame<Game extends TableGame>({ name, className, rules, begin, board, draw }: Parts<Game>) {
  let first: Player = 0
  let game = begin(first)

  const { dialog, title } = createDialog(`panel table-game ${className}`, `${className}-title`)
  title.textContent = name
  const status = document.createElement("p")
  status.setAttribute("role", "status")
  const help = document.createElement("p")
  help.className = "rules"
  help.textContent = rules

  const play = (move: (game: Game) => void) => {
    move(game)
    show()
  }
  const undo = createButton("Undo", () => play(() => game.undo()))
  const again = createButton("New game", () => {
    first = other(first) // the other player starts this time
    game = begin(first)
    show()
  })
  const actions = document.createElement("div")
  actions.className = "actions"
  actions.append(
    undo,
    again,
    createButton("Connect two phones (test)", () => window.open("pair.html")), // a new tab, so this game stays
    createButton("Close", () => dialog.close()),
  )
  const side = document.createElement("div")
  side.append(title, status, help, actions)
  dialog.append(board, side)

  function show() {
    status.textContent = draw(game)
    undo.disabled = !game.canUndo
    again.classList.toggle("primary", game.isOver)
    // The button that was pressed may just have been turned off, and then the keyboard would go to the island.
    const pressed = document.activeElement
    if (pressed instanceof HTMLButtonElement && pressed.disabled)
      (board.querySelector<HTMLButtonElement>("button:enabled") ?? again).focus()
  }

  // Holding Enter presses a button again and again, which could go on to clear a game that was just won.
  dialog.addEventListener("keydown", (event) => {
    if (event.repeat && event.key === "Enter") event.preventDefault()
  })

  show()
  return { open: () => dialog.showModal(), play }
}
