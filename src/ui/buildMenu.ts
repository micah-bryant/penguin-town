import { catalogEntry, OBJECT_TYPES, type ObjectType } from "../sim/catalog"
import { createButton } from "./button"

/** The row of things to build. Returns a function that highlights the chosen one. */
export function createBuildMenu(onPick: (type: ObjectType) => void): (chosen: ObjectType | undefined) => void {
  const menu = document.createElement("nav")
  menu.className = "panel build-menu"
  menu.setAttribute("aria-label", "Build")

  const buttons = new Map<ObjectType, HTMLButtonElement>()
  for (const type of OBJECT_TYPES) {
    const { name, width, depth } = catalogEntry(type)
    const button = createButton(name, () => {
      onPick(type)
      button.blur() // so later key presses go to the game, not the button
    })
    const size = document.createElement("small")
    size.textContent = `${width}×${depth}`
    button.append(size)
    buttons.set(type, button)
    menu.append(button)
  }
  document.body.append(menu)

  return (chosen) => {
    for (const [type, button] of buttons) button.setAttribute("aria-pressed", String(type === chosen))
  }
}
