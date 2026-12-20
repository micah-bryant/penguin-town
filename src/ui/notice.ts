const SHOWN_MS = 8_000

/** Short messages to the player. Returns a function that shows one. */
export function createNotice(): (message: string) => void {
  const box = document.createElement("p")
  box.className = "panel notice"
  box.setAttribute("role", "status")
  box.hidden = true
  document.body.append(box)

  let timer: number | undefined
  return (message) => {
    box.textContent = message
    box.hidden = false
    clearTimeout(timer)
    timer = window.setTimeout(() => (box.hidden = true), SHOWN_MS)
  }
}
