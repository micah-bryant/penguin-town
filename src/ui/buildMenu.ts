import { catalogEntry, OBJECT_TYPES, type ObjectType } from "../sim/catalog"
import type { Island } from "../sim/state"
import { createButton } from "./button"

/** The row of things to build. Returns a function that marks the chosen one and brings the buttons up to date. */
export function createBuildMenu(
  island: Island,
  onPick: (type: ObjectType) => void,
): (chosen: ObjectType | undefined) => void {
  const menu = document.createElement("nav")
  menu.className = "panel build-menu"
  menu.setAttribute("aria-label", "Build")

  const buttons = new Map<ObjectType, { button: HTMLButtonElement; built: HTMLElement }>()
  for (const type of OBJECT_TYPES) {
    const button = createButton(catalogEntry(type).name, () => {
      onPick(type)
      button.blur() // so later key presses go to the game, not the button
    })
    const built = document.createElement("small")
    button.append(built)
    buttons.set(type, { button, built })
    menu.append(button)
  }
  document.body.append(menu)

  return (chosen) => {
    for (const [type, { button, built }] of buttons) {
      const taken = island.isTaken(type)
      if (button.disabled !== taken) {
        built.textContent = taken ? "built" : ""
        button.disabled = taken
      }
      button.setAttribute("aria-pressed", String(type === chosen))
    }
  }
}
