import { type Door, type GameName, GAMES, type RoomName } from "../sim/rooms"
import { createButton } from "./button"
import { createDialog } from "./dialog"

/** Pixels between the button of a door and the edge of the page, the panel or another door, at least. */
const DOOR_MARGIN = 6
/** The smallest a doorway may be on the page, so that a finger can still tap it. */
const SMALLEST_DOORWAY = 48

const clamp = (value: number, low: number, high: number) => Math.max(low, Math.min(high, value))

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
  /** Where each door's button is, for the next ones to stay clear of. */
  const placed: { x: number; y: number; halfWidth: number; halfHeight: number }[] = []
  const bubbles: HTMLElement[] = []
  /**
   * Where a door's name goes around a point of the page, or at the nearest edge if that is out of view. It never goes
   * behind the panel, and moves below or above the doors before it if they are in the way.
   */
  function placeName(i: number, x: number, y: number) {
    const door = doors[i]!
    const halfWidth = door.offsetWidth / 2 + DOOR_MARGIN
    const halfHeight = door.offsetHeight / 2 + DOOR_MARGIN
    const left = clamp(x, halfWidth, canvas.clientWidth - halfWidth)
    const besidePanel = left - halfWidth > panel.offsetLeft + panel.offsetWidth
    const highest = halfHeight + (besidePanel ? 0 : panel.offsetTop + panel.offsetHeight)
    let top = clamp(y, highest, canvas.clientHeight - halfHeight)
    for (const other of placed.slice(0, i))
      if (
        Math.abs(left - other.x) < halfWidth + other.halfWidth &&
        Math.abs(top - other.y) < halfHeight + other.halfHeight
      )
        top = other.y + (halfHeight + other.halfHeight) * (other.y + 3 * halfHeight > canvas.clientHeight ? -1 : 1)
    return { x: left, y: top, halfWidth, halfHeight }
  }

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
        const door = createButton("", () => onDoor(to))
        door.className = "door"
        const words = document.createElement("span") // shown when the doorway is pointed at, or away from it
        words.textContent = label
        door.append(words)
        return door
      })
      panel.before(...doors)
      if (cameThroughDoor) doors[0]?.focus() // the button that was pressed is gone
      title.textContent = name
      canvas.setAttribute("aria-label", `Penguins inside the ${name}`)
    },
    /**
     * Makes the doorway itself the button: `size` is how wide it looks on the page, around a point of the page. If the
     * doorway is out of view, behind the panel or too close to another door, the button shows the door's name
     * instead, as near as it can.
     */
    placeDoor(i: number, x: number, y: number, size: number) {
      const door = doors[i]!
      const half = Math.max(size, SMALLEST_DOORWAY) / 2
      const left = clamp(x, half, canvas.clientWidth - half)
      const top = clamp(y, half, canvas.clientHeight - half)
      const panelRight = panel.offsetLeft + panel.offsetWidth + DOOR_MARGIN
      const panelBottom = panel.offsetTop + panel.offsetHeight + DOOR_MARGIN
      const isBehindPanel = left - half < panelRight && top - half < panelBottom
      const isCrowded = placed
        .slice(0, i)
        .some(
          (other) =>
            Math.abs(left - other.x) < half + other.halfWidth && Math.abs(top - other.y) < half + other.halfHeight,
        )
      const isOnDoorway = Math.hypot(left - x, top - y) < half / 2 && !isBehindPanel && !isCrowded
      door.classList.toggle("away", !isOnDoorway)
      door.style.width = door.style.height = isOnDoorway ? `${2 * half}px` : ""
      if (isOnDoorway) placed[i] = { x: left, y: top, halfWidth: half, halfHeight: half }
      else placed[i] = placeName(i, x, y)
      door.style.transform = `translate(${placed[i]!.x}px, ${placed[i]!.y}px) translate(-50%, -50%)`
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
