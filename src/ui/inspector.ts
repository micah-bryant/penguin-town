import { catalogEntry } from "../sim/catalog"
import type { PlacedObject } from "../sim/state"
import { createButton } from "./button"

interface Actions {
  onMove(id: number): void
  onSell(id: number): void
  onClose(): void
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
    createButton("Move", () => actions.onMove(id)),
    createButton("Sell", () => actions.onSell(id)),
    createButton("Close", actions.onClose),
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
