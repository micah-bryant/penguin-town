import { catalogEntry, THING_TYPES, type ThingType } from "../sim/catalog"
import { createButton } from "./button"
import { createDialog } from "./dialog"

/**
 * A list of the buildings, for going into one without having to find it on the island, behind a button in the corner.
 * `extras` go beside that button, and `notes` at the bottom of the menu.
 */
export function createIslandMenu(
  onEnter: (type: ThingType) => void,
  extras: readonly HTMLElement[],
  notes: readonly HTMLElement[],
) {
  const { dialog, title } = createDialog("panel island-menu", "island-menu-title")
  title.textContent = "Go inside"
  const text = document.createElement("p")
  text.textContent = "Tap a building on the island to go inside, or choose one here."
  const buildings = document.createElement("div")
  buildings.className = "actions"
  for (const type of THING_TYPES.filter((each) => catalogEntry(each).kind === "building"))
    buildings.append(
      createButton(catalogEntry(type).name, () => {
        dialog.close()
        onEnter(type)
      }),
    )
  const close = createButton("Close", () => dialog.close())
  close.className = "primary"
  dialog.append(title, text, buildings, ...notes, close)

  const corner = document.createElement("section")
  corner.className = "panel corner"
  corner.setAttribute("aria-label", "Island")
  corner.append(
    createButton("Buildings", () => dialog.showModal()),
    ...extras,
  )
  document.body.append(corner)
}
