import { createButton } from "./button"
import { createDialog } from "./dialog"

/** The full-screen page for the inside of a building. It calls `onClose` however it is closed. */
export function createRoomDialog(onClose: () => void, onPlay: () => void) {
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

  const bubbles: HTMLElement[] = []
  return {
    canvas,
    keys: dialog,
    open(name: string, hasTable: boolean) {
      play.hidden = !hasTable
      title.textContent = name
      canvas.setAttribute("aria-label", `Penguins inside the ${name}`)
      dialog.showModal()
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
