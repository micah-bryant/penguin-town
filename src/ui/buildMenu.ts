import { catalogEntry, OBJECT_TYPES, type ObjectType } from "../sim/catalog"
import type { Island } from "../sim/state"
import { createButton } from "./button"
import { formatCoins } from "./format"

interface BuildMenu {
  showChosen(type: ObjectType | undefined): void
  /** Brings prices and buttons up to date with the island. */
  refresh(): void
}

/** The row of things to build. */
export function createBuildMenu(island: Island, onPick: (type: ObjectType) => void): BuildMenu {
  const menu = document.createElement("nav")
  menu.className = "panel build-menu"
  menu.setAttribute("aria-label", "Build")

  const buttons = new Map<ObjectType, { button: HTMLButtonElement; price: HTMLElement }>()
  for (const type of OBJECT_TYPES) {
    const { name } = catalogEntry(type)
    const button = createButton(name, () => {
      onPick(type)
      button.blur() // so later key presses go to the game, not the button
    })
    const price = document.createElement("small")
    button.append(price)
    buttons.set(type, { button, price })
    menu.append(button)
  }
  document.body.append(menu)

  let chosen: ObjectType | undefined
  const refresh = () => {
    for (const [type, { button, price }] of buttons) {
      price.textContent = island.isTaken(type) ? "built" : `${formatCoins(catalogEntry(type).cost)} coins`
      button.setAttribute("aria-pressed", String(type === chosen))
      // The chosen one stays on, because pressing it again puts it away.
      button.disabled = !island.canBuy(type) && type !== chosen
    }
  }

  return {
    showChosen(type) {
      chosen = type
      refresh()
    },
    refresh,
  }
}
