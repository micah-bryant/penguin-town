import { GAMES } from "../sim/rooms"
import { createButton } from "./button"
import { createDialog } from "./dialog"

/**
 * Where the game's own files are, unchanged, with Penguin Town's page for them. The address is the folder's, as the
 * game builds the addresses of its sounds from it.
 */
const PAGE = `${import.meta.env.BASE_URL}a-dark-room/`
/** Before each thing the game stores, so that it keeps to its own and clearing them leaves the island alone. */
const PREFIX = "penguin-town:a-dark-room:"
/**
 * The only things the game stores, and the most characters each may have: several times what a whole game saves. A save
 * pasted into the game can run code in its sandbox, which mustn't fill the storage this site shares with others.
 */
const KEYS = new Set<unknown>(["gameState", "lang"])
const LARGEST = 200_000

const keptKeys = () =>
  Array.from({ length: localStorage.length }, (_, i) => localStorage.key(i)!).filter((key) => key.startsWith(PREFIX))

/** Everything the game has stored, without the prefix. */
const kept = () => Object.fromEntries(keptKeys().map((key) => [key.slice(PREFIX.length), localStorage.getItem(key)!]))

/**
 * A Dark Room, by Doublespeak Games, as it is: its page in a sandbox, which can't reach the island or what it stores.
 * Penguin Town keeps the game's saves for it. Returns a function that opens it.
 */
export function createDarkRoom(): () => void {
  const { dialog, title } = createDialog("panel dark-room", "a-dark-room-title")
  title.textContent = GAMES.aDarkRoom
  const top = document.createElement("div")
  top.append(
    title,
    createButton("Close", () => dialog.close()),
  )
  const sideways = document.createElement("p")
  sideways.className = "sideways"
  sideways.textContent = "Turn your phone sideways: the game is made for a wide screen."
  dialog.append(top, sideways)
  let frame: HTMLIFrameElement | undefined
  // The game goes on while closed, as in a tab in the background, but its sounds stop: the island has none.
  dialog.addEventListener("close", () => frame?.contentWindow?.postMessage({ kind: "hidden" }, "*"))

  /**
   * A secret the game gets with its saves and sends back with each message, in place of its sender: what it sends just
   * before its page reloads, as restarting does, arrives with no sender. Other windows, such as the pages the game's
   * links open, can reach Penguin Town too, and their messages are refused.
   */
  const ticket = crypto.randomUUID()
  window.addEventListener("message", ({ source, data }) => {
    const game = frame?.contentWindow
    if (!game || typeof data !== "object" || data === null) return
    if (data.kind === "load") {
      // Sent before the game has the ticket, so its sender is checked.
      if (source === game) game.postMessage({ kind: "saved", items: kept(), ticket }, "*") // it has no origin to name
      return
    }
    if (data.ticket !== ticket) return
    if (data.kind === "close")
      dialog.close() // Esc, pressed in the game
    else if (data.kind === "clear") for (const key of keptKeys()) localStorage.removeItem(key)
    else if (
      data.kind === "set" &&
      KEYS.has(data.key) &&
      typeof data.value === "string" &&
      data.value.length <= LARGEST
    )
      try {
        localStorage.setItem(PREFIX + data.key, data.value)
      } catch {
        // The browser's storage is full: the game plays on, as it would on its own site, without saving.
      }
  })

  return () => {
    if (!frame) {
      // Loaded the first time it opens.
      frame = document.createElement("iframe")
      frame.title = GAMES.aDarkRoom
      frame.sandbox.add("allow-scripts", "allow-popups", "allow-popups-to-escape-sandbox") // its links open new tabs
      const address = new URLSearchParams({ ignorebrowser: "true" }) // the game's own switch to play on phones too
      const lang = localStorage.getItem(`${PREFIX}lang`)
      if (lang !== null) address.set("lang", lang)
      frame.src = `${PAGE}?${address}`
      dialog.append(frame)
    } else frame.contentWindow?.postMessage({ kind: "shown" }, "*")
    dialog.showModal()
    frame.focus()
  }
}
