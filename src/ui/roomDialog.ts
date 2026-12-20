import { createButton } from "./button"
import { createDialog } from "./dialog"

/** Pixels between the door's button and the edge of the page, at least. */
const DOOR_MARGIN = 6

/** The full-screen page for the inside of a building. It calls `onClose` however it is closed. */
export function createRoomDialog(onClose: () => void, onPlay: () => void, onDoor: () => void) {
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
  const door = createButton("", onDoor)
  door.className = "door"
  dialog.append(canvas, door, panel)

  const bubbles: HTMLElement[] = []
  return {
    canvas,
    keys: dialog,
    open: () => dialog.showModal(),
    /** Leave out `doorLabel` when there is no way to another room. */
    describe(name: string, hasTable: boolean, doorLabel?: string) {
      play.hidden = !hasTable
      door.hidden = !doorLabel
      door.textContent = doorLabel ?? ""
      title.textContent = name
      canvas.setAttribute("aria-label", `Penguins inside the ${name}`)
    },
    /** Puts the door's button around a point of the page, or at the nearest edge if that is out of view. */
    placeDoor(x: number, y: number) {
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
