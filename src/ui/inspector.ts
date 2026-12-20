import { catalogEntry, type ObjectType } from "../sim/catalog"
import type { PlacedObject } from "../sim/state"
import { createButton } from "./button"

interface Actions {
  onGoInside(type: ObjectType): void
  onMove(id: number): void
  onRemove(id: number): void
  onClose(): void
}

/** The panel for the selected object. Returns a function that shows or hides it. */
export function createInspector(actions: Actions): (object: PlacedObject | undefined) => void {
  let id = 0
  let type: ObjectType = "igloo"
  const panel = document.createElement("section")
  panel.className = "panel inspector"
  panel.setAttribute("aria-label", "Selected")
  panel.hidden = true

  const title = document.createElement("h2")
  const enter = createButton("Go inside", () => actions.onGoInside(type))
  enter.className = "primary"
  const buttons = document.createElement("div")
  buttons.className = "actions"
  buttons.append(
    enter,
    createButton("Move", () => actions.onMove(id)),
    createButton("Remove", () => actions.onRemove(id)),
    createButton("Close", actions.onClose),
  )
  panel.append(title, buttons)
  document.body.append(panel)

  return (object) => {
    panel.hidden = object === undefined
    if (!object) return
    ;({ id, type } = object)
    const { name, kind } = catalogEntry(type)
    enter.hidden = kind !== "building"
    title.textContent = name
  }
}
