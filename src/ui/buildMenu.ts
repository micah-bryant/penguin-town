import { catalogEntry, OBJECT_TYPES, type ObjectType } from "../sim/catalog"
import { createButton } from "./button"
import { formatCoins } from "./format"

interface BuildMenu {
  showChosen(type: ObjectType | undefined): void
  showAffordable(coins: number): void
}

/** The row of things to build. */
export function createBuildMenu(onPick: (type: ObjectType) => void): BuildMenu {
  const menu = document.createElement("nav")
  menu.className = "panel build-menu"
  menu.setAttribute("aria-label", "Build")

  const buttons = new Map<ObjectType, HTMLButtonElement>()
  for (const type of OBJECT_TYPES) {
    const { name, cost } = catalogEntry(type)
    const button = createButton(name, () => {
      onPick(type)
      button.blur() // so later key presses go to the game, not the button
    })
    const price = document.createElement("small")
    price.textContent = `${formatCoins(cost)} coins`
    button.append(price)
    buttons.set(type, button)
    menu.append(button)
  }
  document.body.append(menu)

  let chosen: ObjectType | undefined
  let coins = 0
  const update = () => {
    for (const [type, button] of buttons) {
      button.setAttribute("aria-pressed", String(type === chosen))
      // The chosen one stays on, because pressing it again puts it away.
      button.disabled = catalogEntry(type).cost > coins && type !== chosen
    }
  }

  return {
    showChosen(type) {
      chosen = type
      update()
    },
    showAffordable(amount) {
      coins = amount
      update()
    },
  }
}
