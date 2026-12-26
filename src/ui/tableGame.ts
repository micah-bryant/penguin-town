import { type Message, readMessage, respond, writeMessage } from "../pair/messages"
import { type Pairing, startInvite, startJoin } from "../pair/pairing"
import { type GameName, GAMES } from "../sim/rooms"
import { other, type Player, type TableGame } from "../sim/tableGame"
import { createButton } from "./button"
import { createDialog } from "./dialog"

/** What the two players of every table game are called. */
export const NAMES = ["Star", "Moon"] as const

/** Whether the player asked their device for less movement. */
export const isStill = () => matchMedia("(prefers-reduced-motion: reduce)").matches

interface Parts<Game, Move> {
  game: GameName
  className: string
  /** A short reminder, below the status. */
  rules: string
  begin(first: Player): Game
  /**
   * Holds the buttons to play with. It has the class `flipped` while this phone plays Moon with another phone, so that
   * a board can turn Moon's side toward its player, with the buttons in the order they then show.
   */
  board: HTMLElement
  /** Brings the board up to date. Returns what to tell the players. */
  draw(game: Game): string
  /** Makes a move, which the game ignores if it isn't allowed. Moves are plain data, to send to another phone. */
  apply(game: Game, move: Move): void
  /** Whether something from another phone is a move, which `apply` can be given safely. */
  isMove(value: unknown): value is Move
}

/**
 * A dialog with a table game for two players, who share one device or play on two phones on the same Wi-Fi.
 * `play` makes a move and shows it, and `show` draws the board again. `join` takes an invitation from another phone.
 */
export function createTableGame<Game extends TableGame, Move>(parts: Parts<Game, Move>) {
  const { board, draw, apply, isMove } = parts
  let first: Player = 0
  let game = parts.begin(first)
  /** Getting two phones to find each other, or playing on two phones once `channel` is open. */
  let pairing: Pairing | undefined
  let channel: RTCDataChannel | undefined
  /** Which player this phone is, while two phones play together. */
  let me: Player | undefined
  /** How many games the two phones have started together. */
  let round = 0
  /** About the other phone, before the status. */
  let news = ""

  const { dialog, title } = createDialog(`panel table-game ${parts.className}`, `${parts.className}-title`)
  title.textContent = GAMES[parts.game]
  const status = document.createElement("p")
  status.setAttribute("role", "status")
  const help = document.createElement("p")
  help.className = "rules"
  help.textContent = parts.rules
  board.tabIndex = -1 // where the keyboard waits while the other phone has its turn

  const begin = (starter: Player) => {
    first = starter
    game = parts.begin(first)
    show()
  }
  const send = (message: Message<Move>) => channel?.send(writeMessage(message))

  /** Makes a move on this phone, unless it is the other phone's turn. */
  const play = (move: Move) => {
    if (me !== undefined && game.turn !== me) return
    apply(game, move)
    send({ kind: "move", round, move })
    show()
  }
  const undo = createButton("Undo", () => {
    game.undo()
    show()
  })
  const again = createButton("New game", () => {
    begin(other(first)) // the other player starts this time
    if (channel) send({ kind: "new", round: ++round, first })
  })
  const phones = createButton("", () => (pairing ? leave() : pair(startInvite(parts.game), 0)))
  const actions = document.createElement("div")
  actions.className = "actions"
  actions.append(
    undo,
    again,
    phones,
    createButton("Close", () => dialog.close()),
  )
  const side = document.createElement("div")
  side.append(title, status, help, actions)
  dialog.append(board, side)

  /** Pairs with another phone, which plays the other player: the phone that invited plays Star. */
  function pair(started: Pairing, player: Player) {
    pairing = started
    news = ""
    side.append(started.element)
    show()
    started.connected.then(
      ({ connection, channel: opened }) => {
        if (pairing !== started) return // given up on
        const hadKeyboard = started.element.contains(document.activeElement)
        started.element.remove()
        channel = opened
        me = player
        opened.addEventListener("message", ({ data }) => receive(data))
        const gone = () => pairing === started && leave("The other phone has left.")
        opened.addEventListener("close", gone)
        connection.addEventListener("connectionstatechange", () => {
          if (connection.connectionState === "failed") gone()
        })
        if (player === 0) {
          round++ // before drawing, so that New game is on
          begin(0) // the phone that invited starts
          send({ kind: "new", round, first })
        } else show()
        if (hadKeyboard) (board.querySelector<HTMLButtonElement>("button:enabled") ?? board).focus() // not lost
      },
      () => {}, // the steps say what went wrong
    )
  }

  function leave(why = "") {
    pairing?.stop()
    pairing?.element.remove()
    pairing = channel = me = undefined
    round = 0 // the next pairing counts from the start
    news = why
    show()
  }

  function receive(data: unknown) {
    const message = readMessage(data, isMove)
    if (!message || me === undefined) return
    const response = respond(message, round, game.turn === me)
    if (response === "begin" && message.kind === "new") {
      round = message.round
      begin(message.first)
    } else if (response === "move" && message.kind === "move") {
      apply(game, message.move)
      show()
    }
  }

  function show() {
    const isPairing = pairing !== undefined && channel === undefined
    board.hidden = help.hidden = status.hidden = isPairing // the steps take their place
    board.classList.toggle("flipped", me === 1)
    // The player whose turn it is, so that the board and status take their color.
    if (isPairing || game.isOver) delete dialog.dataset.turn
    else dialog.dataset.turn = NAMES[game.turn].toLowerCase()
    const isMine = game.turn === me && !game.isOver
    const you = me === undefined ? "" : ` You play ${NAMES[me]}${isMine ? ", so it's your turn!" : "."}`
    status.textContent = `${news && `${news} `}${draw(game)}${you}`
    if (me !== undefined && game.turn !== me)
      for (const button of board.querySelectorAll("button")) button.disabled = true
    again.hidden = isPairing
    undo.hidden = isPairing || me !== undefined // a move can't be taken back on two phones
    undo.disabled = !game.canUndo
    again.classList.toggle("primary", game.isOver)
    again.disabled = channel !== undefined && round === 0 // until the first game together begins
    phones.textContent = channel ? "Stop playing on two phones" : isPairing ? "Cancel" : "Play on two phones"
    // The button that was pressed may just have been turned off, and then the keyboard would go to the island.
    const pressed = document.activeElement
    if (pressed instanceof HTMLButtonElement && pressed.disabled)
      (board.querySelector<HTMLButtonElement>("button:enabled") ?? (game.isOver ? again : board)).focus()
  }

  // Holding Enter presses a button again and again, which could go on to clear a game that was just won.
  dialog.addEventListener("keydown", (event) => {
    if (event.repeat && event.key === "Enter") event.preventDefault()
  })

  // An invitation ends with the window, so that nothing goes on asking for a reply.
  dialog.addEventListener("close", () => {
    if (pairing && !channel) leave()
  })

  show()
  return {
    open: () => dialog.showModal(),
    play,
    show,
    /** Opens the game to play with the phone that sent an invitation. */
    join(code: string, secret?: string) {
      pair(startJoin(parts.game, code, secret), 1)
      dialog.showModal() // after that, so that the keyboard is on Play
    },
  }
}
