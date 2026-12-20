import { createButton } from "./button"

/** Messages the player shouldn't miss. Returns a function that shows one until it is dismissed. */
export function createNotice(): (message: string) => void {
  const box = document.createElement("div")
  box.className = "panel notice"
  box.setAttribute("role", "status")
  box.hidden = true
  const text = document.createElement("p")
  box.append(
    text,
    createButton("OK", () => (box.hidden = true)),
  )
  document.body.append(box)

  return (message) => {
    text.textContent = message
    box.hidden = false
  }
}
