import { catalogEntry, OBJECT_TYPES, type ObjectType } from "../sim/catalog"
import type { Island } from "../sim/state"
import { createButton } from "./button"
import { formatCoins } from "./format"

/** The row of things to build. Returns a function that marks the chosen one and brings the buttons up to date. */
export function createBuildMenu(
  island: Island,
  onPick: (type: ObjectType) => void,
): (chosen: ObjectType | undefined) => void {
  const menu = document.createElement("nav")
  menu.className = "panel build-menu"
  menu.setAttribute("aria-label", "Build")

  const buttons = new Map<ObjectType, { button: HTMLButtonElement; price: HTMLElement; cost: string }>()
  for (const type of OBJECT_TYPES) {
    const { name, cost } = catalogEntry(type)
    const button = createButton(name, () => {
      onPick(type)
      button.blur() // so later key presses go to the game, not the button
    })
    const price = document.createElement("small")
    button.append(price)
    buttons.set(type, { button, price, cost: `${formatCoins(cost)} coins` })
    menu.append(button)
  }
  document.body.append(menu)

  return (chosen) => {
    for (const [type, { button, price, cost }] of buttons) {
      const text = island.isTaken(type) ? "built" : cost
      if (price.textContent !== text) price.textContent = text
      button.setAttribute("aria-pressed", String(type === chosen))
      // The chosen one stays on, because pressing it again puts it away.
      button.disabled = !island.canBuy(type) && type !== chosen
    }
  }
}
