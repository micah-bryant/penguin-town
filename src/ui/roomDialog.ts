import { createButton } from "./button"
import { createDialog } from "./dialog"

/** Pixels between the door's button and the edge of the page, at least. */
const DOOR_MARGIN = 6

/** The full-screen page for the inside of a building. It calls `onClose` however it is closed. */
export function createRoomDialog(onClose: () => void, onPlay: () => void, onDoor: (i: number) => void) {
  const { dialog, title } = createDialog("room", "room-title")
  dialog.addEventListener("close", onClose)

  const canvas = document.createElement("canvas")
  canvas.setAttribute("role", "img")
  const panel = document.createElement("div")
  panel.className = "panel"
  const status = document.createElement("p")
  status.setAttribute("role", "status")
  const play = createButton("Play Frosty Four", onPlay)
  play.className = "primary"
  panel.append(
    createButton("Back to the island", () => dialog.close()),
    title,
    play,
    status,
  )
  dialog.append(canvas, panel)

  let doors: HTMLButtonElement[] = []
  const bubbles: HTMLElement[] = []
  return {
    canvas,
    keys: dialog,
    open: () => dialog.showModal(),
    /** `doorLabels` has the words for each way to another room. */
    describe(name: string, hasTable: boolean, doorLabels: string[] = []) {
      play.hidden = !hasTable
      const cameThroughDoor = doors.some((door) => door === document.activeElement)
      for (const door of doors) door.remove()
      doors = doorLabels.map((label, i) => {
        const door = createButton(label, () => onDoor(i))
        door.className = "door"
        return door
      })
      panel.before(...doors)
      if (cameThroughDoor) doors[0]?.focus() // the button that was pressed is gone
      title.textContent = name
      canvas.setAttribute("aria-label", `Penguins inside the ${name}`)
    },
    /** Puts a door's button around a point of the page, or at the nearest edge if that is out of view. */
    placeDoor(i: number, x: number, y: number) {
      const door = doors[i]!
      const halfWidth = door.offsetWidth / 2 + DOOR_MARGIN
      const halfHeight = door.offsetHeight / 2 + DOOR_MARGIN
      const left = Math.max(halfWidth, Math.min(canvas.clientWidth - halfWidth, x))
      const top = Math.max(halfHeight, Math.min(canvas.clientHeight - halfHeight, y))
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
