import { catalogEntry } from "../sim/catalog"
import type { ToolStatus } from "../tools"
import { createButton } from "./button"

interface Actions {
  onPlace(): void
  onRotate(): void
  onCancel(): void
}

/** Controls for whatever is about to be placed. Returns a function that updates or hides them. */
export function createPlaceBar(actions: Actions): (holding: ToolStatus["holding"]) => void {
  const bar = document.createElement("section")
  bar.className = "panel place-bar"
  bar.setAttribute("aria-label", "Placing")
  bar.hidden = true

  const hint = document.createElement("p")
  const place = createButton("Place", actions.onPlace)
  place.className = "primary"
  const rotate = createButton("Rotate", actions.onRotate)
  const cancel = createButton("Done", actions.onCancel)
  bar.append(hint, rotate, place, cancel)
  document.body.append(bar)

  return (holding) => {
    bar.hidden = holding === undefined
    if (!holding) return
    const { name, paintable, at } = catalogEntry(holding.type)
    const where = at ? { sea: "in the sea", coast: "by the sea", shore: "on the shore" }[at] : "to build there"
    const how = paintable ? "drag to draw" : `${holding.touch ? "tap" : "click"} a spot ${where}`
    // This runs at every move of the pointer, and the page has less to do when the words stay.
    const text = `${name}: ${how}`
    if (hint.textContent !== text) hint.textContent = text
    rotate.hidden = paintable === true || at === "shore" // the coast decides which way it faces
    place.hidden = paintable === true || !holding.touch
    place.disabled = !holding.canPlace
    const done = holding.moving ? "Cancel" : "Done"
    if (cancel.textContent !== done) cancel.textContent = done
  }
}
