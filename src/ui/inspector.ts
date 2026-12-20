import { catalogEntry } from "../sim/catalog"
import type { PlacedObject } from "../sim/state"

interface Actions {
  onMove(id: number): void
  onSell(id: number): void
  onClose(): void
}

function button(label: string, onClick: () => void): HTMLButtonElement {
  const element = document.createElement("button")
  element.type = "button"
  element.textContent = label
  element.addEventListener("click", onClick)
  return element
}

/** The panel for the selected object. Returns a function that shows or hides it. */
export function createInspector(actions: Actions): (object: PlacedObject | undefined) => void {
  let id = 0
  const panel = document.createElement("section")
  panel.className = "panel inspector"
  panel.setAttribute("aria-label", "Selected")
  panel.hidden = true

  const title = document.createElement("h2")
  const buttons = document.createElement("div")
  buttons.className = "actions"
  buttons.append(
    button("Move", () => actions.onMove(id)),
    button("Sell", () => actions.onSell(id)),
    button("Close", () => actions.onClose()),
  )
  panel.append(title, buttons)
  document.body.append(panel)

  return (object) => {
    panel.hidden = object === undefined
    if (!object) return
    id = object.id
    title.textContent = catalogEntry(object.type).name
  }
}
