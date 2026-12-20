import { type Door, type GameName, GAMES, type RoomName } from "../sim/rooms"
import { createButton } from "./button"
import { createDialog } from "./dialog"

/** Pixels between the button of a door and the edge of the page, the panel or another door, at least. */
const DOOR_MARGIN = 6

/** The full-screen page for the inside of a building. It calls `onClose` however it is closed. */
export function createRoomDialog(
  onClose: () => void,
  onPlay: (game: GameName) => void,
  onDoor: (to: RoomName) => void,
) {
  const { dialog, title } = createDialog("room", "room-title")
  dialog.addEventListener("close", onClose)

  const canvas = document.createElement("canvas")
  canvas.setAttribute("role", "img")
  const panel = document.createElement("div")
  panel.className = "panel"
  const status = document.createElement("p")
  status.setAttribute("role", "status")
  panel.append(
    createButton("Back to the island", () => dialog.close()),
    title,
    status,
  )
  dialog.append(canvas, panel)

  let tables: HTMLButtonElement[] = []
  let doors: HTMLButtonElement[] = []
  /** The middle of each door's button, for the next ones to stay clear of. */
  const middles: { x: number; y: number }[] = []
  const bubbles: HTMLElement[] = []
  return {
    canvas,
    keys: dialog,
    open: () => dialog.showModal(),
    describe(name: string, games: readonly GameName[] = [], ways: readonly Door[] = []) {
      for (const table of tables) table.remove()
      tables = games.map((game) => {
        const table = createButton(`Play ${GAMES[game]}`, () => onPlay(game))
        table.className = "primary"
        return table
      })
      status.before(...tables)
      const cameThroughDoor = doors.some((door) => door === document.activeElement)
      for (const door of doors) door.remove()
      doors = ways.map(({ to, label }) => {
        const door = createButton(label, () => onDoor(to))
        door.className = "door"
        return door
      })
      panel.before(...doors)
      if (cameThroughDoor) doors[0]?.focus() // the button that was pressed is gone
      title.textContent = name
      canvas.setAttribute("aria-label", `Penguins inside the ${name}`)
    },
    /**
     * Puts a door's button around a point of the page, or at the nearest edge if that is out of view.
     * It never goes behind the panel, and moves below or above the doors before it if they are in the way.
     */
    placeDoor(i: number, x: number, y: number) {
      const door = doors[i]!
      const halfWidth = door.offsetWidth / 2 + DOOR_MARGIN
      const halfHeight = door.offsetHeight / 2 + DOOR_MARGIN
      const left = Math.max(halfWidth, Math.min(canvas.clientWidth - halfWidth, x))
      const besidePanel = left - halfWidth > panel.offsetLeft + panel.offsetWidth
      const highest = halfHeight + (besidePanel ? 0 : panel.offsetTop + panel.offsetHeight)
      let top = Math.max(highest, Math.min(canvas.clientHeight - halfHeight, y))
      for (const [j, other] of middles.slice(0, i).entries()) {
        const reach = halfWidth + doors[j]!.offsetWidth / 2
        if (Math.abs(left - other.x) < reach && Math.abs(top - other.y) < 2 * halfHeight)
          top = other.y + 2 * halfHeight * (other.y + 3 * halfHeight > canvas.clientHeight ? -1 : 1)
      }
      middles[i] = { x: left, y: top }
      door.style.transform = `translate(${left}px, ${top}px) translate(-50%, -50%)`
    },
    /** Tells the player how loading is going. An empty text removes the line. */
    showStatus(text: string) {
      status.textContent = text
      status.hidden = text === ""
    },
    /** Shows a thought bubble with its bottom at a point of the page, or hides it when there is no text. */
    showBubble(i: number, text: string | undefined, x = 0, y = 0) {
      let bubble = bubbles[i]
      if (!bubble) {
        if (!text) return
        bubble = bubbles[i] = document.createElement("span")
        bubble.className = "bubble"
        bubble.setAttribute("aria-hidden", "true")
        canvas.after(bubble) // under the panel
      }
      bubble.hidden = !text
      if (!text) return
      if (bubble.textContent !== text) bubble.textContent = text
      bubble.style.transform = `translate(${x}px, ${y}px) translate(-50%, -100%)`
    },
  }
}
