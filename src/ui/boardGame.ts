import { BoardGame, columnOf, type Move, type Position, rowOf, type Rules, SIDE } from "../sim/boardGame"
import type { GameName } from "../sim/rooms"
import { createButton } from "./button"
import { createTableGame, isStill, NAMES } from "./tableGame"

/** How long a piece takes to its new square, in milliseconds. */
const SLIDE = 350

interface Parts<Kind extends string, P extends Position<Kind>> {
  game: GameName
  help: string
  rules: Rules<P>
  /** The outline of each piece, as an SVG path within 40 by 40. */
  shapes: Record<Kind, string>
  /** What to tell the players. */
  describe(game: BoardGame<Kind, P>): string
}

const SVG = "http://www.w3.org/2000/svg"

function createPiece(outline: string, className: string): SVGElement {
  const svg = document.createElementNS(SVG, "svg")
  const path = document.createElementNS(SVG, "path")
  svg.setAttribute("viewBox", "0 0 40 40")
  svg.setAttribute("class", className)
  path.setAttribute("d", outline)
  svg.append(path)
  return svg
}

const isSquare = (value: unknown) =>
  Number.isInteger(value) && (value as number) >= 0 && (value as number) < SIDE * SIDE

/** A game on a board with 64 squares: tap a piece, then where it goes. */
export function createBoardGame<Kind extends string, P extends Position<Kind>>(parts: Parts<Kind, P>) {
  const board = document.createElement("div")
  board.className = "squares"
  const buttons = Array.from({ length: SIDE * SIDE }, (_, square) => {
    const button = createButton("", () => press(square))
    button.classList.toggle("dark", (columnOf(square) + rowOf(square)) % 2 === 0)
    return button
  })
  /** The squares as the page lists them, row 8 first. Turned toward Moon, the same squares come in the opposite order. */
  const fromTop = Array.from({ length: SIDE }, (_, i) => buttons.slice((SIDE - 1 - i) * SIDE, (SIDE - i) * SIDE)).flat()
  board.append(...fromTop)
  let isTurned = false

  let shown: BoardGame<Kind, P> | undefined
  /** The square of the piece that the player wants to move. */
  let picked: number | undefined
  /** The move that was just made, until it is shown. */
  let made: Move | undefined

  const press = (square: number) => {
    const from = picked
    if (from !== undefined && shown?.movesFrom(from).includes(square)) {
      picked = square // in checkers, the same piece may go on
      table.play({ from, to: square })
    } else {
      picked = picked === square ? undefined : square
      table.show()
    }
  }

  const draw = (game: BoardGame<Kind, P>) => {
    if (isTurned !== board.classList.contains("flipped")) {
      isTurned = !isTurned
      const focused = document.activeElement
      board.append(...(isTurned ? fromTop.toReversed() : fromTop)) // so that the keyboard goes the way the eye does
      if (focused instanceof HTMLElement && board.contains(focused)) focused.focus() // moving it took the keyboard away
    }
    const isNew = game !== shown
    shown = game
    if (picked !== undefined && (isNew || game.movesFrom(picked).length === 0)) picked = undefined
    const targets = picked === undefined ? [] : game.movesFrom(picked)
    for (const [square, button] of buttons.entries()) {
      const piece = game.position.squares[square]
      const isTarget = targets.includes(square)
      button.replaceChildren(
        ...(piece ? [createPiece(parts.shapes[piece.kind], NAMES[piece.player].toLowerCase())] : []),
      )
      button.disabled = !isTarget && game.movesFrom(square).length === 0
      button.classList.toggle("target", isTarget)
      button.setAttribute("aria-pressed", String(square === picked))
      const name = "abcdefgh"[columnOf(square)]! + (rowOf(square) + 1)
      const content = piece ? `${NAMES[piece.player]}'s ${piece.kind}` : "empty"
      const where = square === picked ? ", stop here" : ", go here" // in checkers, after a capture
      button.setAttribute("aria-label", `${name}: ${content}${isTarget ? where : ""}`)
    }
    if (made && made.from !== made.to && !isStill()) slide(made) // a checkers piece that stops stays put
    made = undefined
    return parts.describe(game)
  }

  /** Lets a piece that was just moved come from where it was. */
  const slide = ({ from, to }: Move) => {
    const [right, up] = [columnOf(from) - columnOf(to), rowOf(from) - rowOf(to)]
    const turned = isTurned ? -1 : 1 // the board is upside down, and so is the way
    const start = `translate(${turned * right * 100}%, ${-turned * up * 100}%)`
    buttons[to]!.firstElementChild!.animate(
      { transform: [start, "none"], zIndex: [1, 1] }, // above the pieces it passes
      { duration: SLIDE, easing: "ease-in-out" },
    )
  }

  const table = createTableGame({
    game: parts.game,
    className: parts.game,
    rules: parts.help,
    begin: (first) => new BoardGame<Kind, P>(parts.rules, first),
    board,
    draw,
    apply(game, move: Move) {
      if (!game.movesFrom(move.from).includes(move.to)) return
      made = move
      game.move(move)
    },
    isMove: (value): value is Move =>
      typeof value === "object" && value !== null && isSquare((value as Move).from) && isSquare((value as Move).to),
  })
  return table
}
