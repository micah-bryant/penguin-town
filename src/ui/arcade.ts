import type { ArcadeGame, Key } from "../sim/arcade"
import { type GameName, GAMES } from "../sim/rooms"
import { createButton } from "./button"
import { createDialog } from "./dialog"

const KEYS: Record<string, Key> = {
  ArrowLeft: "left",
  ArrowRight: "right",
  ArrowUp: "up",
  ArrowDown: "down",
  KeyA: "left",
  KeyD: "right",
  KeyW: "up",
  KeyS: "down",
  Space: "fire",
}
const SYMBOLS: Record<Key, string> = { left: "◀", right: "▶", up: "▲", down: "▼", fire: "●" }

/** The longest step in seconds, so that nothing jumps far after the page was busy. */
const LONGEST_STEP = 0.05
/** Pixels of the screen's longer side. */
const SHARPNESS = 900

interface Parts<Game extends ArcadeGame> {
  game: GameName
  help: string
  /** The size of the screen in the game's own units. */
  width: number
  height: number
  /** Buttons for players without a keyboard, with the words that screen readers say. */
  touchKeys: Partial<Record<Key, string>>
  begin(): Game
  draw(context: CanvasRenderingContext2D, game: Game): void
  /** What else to show beside the level and the score. */
  describe?(game: Game): string
  /** What to say once the game is over, if it didn't end badly. */
  praise?(game: Game): string | undefined
  /** A finger or the mouse picks a place on the screen. */
  onTap?(game: Game, x: number, y: number): void
  /** The mouse points at a place on the screen, or a finger moves over it. */
  onPoint?(game: Game, x: number, y: number): void
}

function setText(element: HTMLElement, text: string) {
  if (element.textContent !== text) element.textContent = text // the page has less to do, and screen readers stay quiet
}

/** An arcade machine: a screen, keys and buttons around a game. Returns a function that opens it. */
export function createArcadeMachine<Game extends ArcadeGame>(parts: Parts<Game>): () => void {
  let game = parts.begin()
  let hasStarted = false
  let isRunning = false
  const held = new Set<Key>()

  const { dialog, title } = createDialog("panel arcade", `${parts.game}-title`)
  title.textContent = GAMES[parts.game]
  const canvas = document.createElement("canvas")
  const scale = SHARPNESS / Math.max(parts.width, parts.height)
  canvas.width = parts.width * scale
  canvas.height = parts.height * scale
  canvas.tabIndex = 0
  canvas.setAttribute("role", "application")
  canvas.setAttribute("aria-label", `The screen of ${GAMES[parts.game]}`)
  canvas.style.setProperty("--shape", String(parts.height / parts.width))
  const context = canvas.getContext("2d")!
  context.scale(scale, scale)

  const score = document.createElement("p")
  const status = document.createElement("p")
  status.setAttribute("role", "status")
  const help = document.createElement("p")
  help.className = "rules"
  help.textContent = parts.help

  const run = () => {
    hasStarted = isRunning = true
    show()
    canvas.focus() // where the keys belong to the game
    last = performance.now()
    requestAnimationFrame(tick)
  }
  const pause = () => {
    isRunning = false
    held.clear()
    show()
  }
  const go = createButton("", () => (isRunning ? pause() : run()))
  const again = createButton("New game", () => {
    game = parts.begin()
    if (!isRunning) run()
  })
  const actions = document.createElement("div")
  actions.className = "actions"
  actions.append(
    go,
    again,
    createButton("Close", () => dialog.close()),
  )

  const press = (key: Key) => {
    if (!isRunning) return
    held.add(key)
    game.press(key)
  }
  canvas.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.repeat && !isRunning) return (game.isOver ? again : go).click()
    const key = KEYS[event.code]
    if (!key || event.ctrlKey || event.metaKey || event.altKey) return
    event.preventDefault()
    if (!event.repeat) press(key)
  })
  canvas.addEventListener("keyup", (event) => {
    const key = KEYS[event.code]
    if (key) held.delete(key)
  })
  canvas.addEventListener("blur", () => {
    if (isRunning) pause() // the keys would no longer reach the game
  })
  /** Calls a function with the place of a pointer, in the game's own units, while the game runs. */
  const atPointer = (use?: (game: Game, x: number, y: number) => void) => (event: PointerEvent) => {
    const { width, height } = canvas.getBoundingClientRect()
    if (isRunning) use?.(game, (event.offsetX / width) * parts.width, (event.offsetY / height) * parts.height)
  }
  const tap = atPointer(parts.onTap)
  canvas.addEventListener("pointerdown", (event) => event.button === 0 && tap(event)) // not a right click
  canvas.addEventListener("pointerdown", atPointer(parts.onPoint))
  canvas.addEventListener("pointermove", atPointer(parts.onPoint))

  const pad = document.createElement("div")
  pad.className = "pad"
  for (const [key, label] of Object.entries(parts.touchKeys) as [Key, string][]) {
    const button = createButton(SYMBOLS[key], () => {})
    button.tabIndex = -1 // a keyboard has its own keys
    button.setAttribute("aria-label", label)
    button.addEventListener("pointerdown", (event) => {
      button.setPointerCapture(event.pointerId)
      press(key)
    })
    button.addEventListener("lostpointercapture", () => held.delete(key))
    button.addEventListener("contextmenu", (event) => event.preventDefault()) // from a long press
    pad.append(button)
  }
  for (const button of [go, again, ...pad.children])
    button.addEventListener("mousedown", (event) => event.preventDefault()) // the screen keeps the focus
  const side = document.createElement("div")
  side.append(title, score, status, help, actions)
  dialog.append(canvas, pad, side)

  dialog.addEventListener("close", pause)
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && isRunning) pause()
  })

  let last = 0
  function tick(now: number) {
    if (!isRunning) return
    // A frame's time can be a little before the moment the game was started: a game never steps back.
    game.advance(Math.max(0, Math.min((now - last) / 1000, LONGEST_STEP)), held)
    last = now
    if (game.isOver) pause()
    else {
      show()
      requestAnimationFrame(tick)
    }
  }

  function show() {
    context.clearRect(0, 0, parts.width, parts.height)
    context.save()
    parts.draw(context, game)
    context.restore()
    setText(score, [`Level ${game.level}`, `Score ${game.score}`, parts.describe?.(game)].filter(Boolean).join(" · "))
    const praise = parts.praise?.(game)
    setText(status, game.isOver ? (praise ?? `Game over! You reached level ${game.level}.`) : (praise ?? ""))
    setText(go, isRunning ? "Pause" : hasStarted ? "Go on" : "Start")
    go.hidden = game.isOver
    again.hidden = !hasStarted
    again.classList.toggle("primary", game.isOver)
    go.classList.toggle("primary", !isRunning)
  }

  return () => {
    show()
    dialog.showModal()
    ;(game.isOver ? again : go).focus()
  }
}
