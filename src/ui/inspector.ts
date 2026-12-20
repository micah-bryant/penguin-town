import { catalogEntry, type ObjectType } from "../sim/catalog"
import { effects, refund, upgradeCost } from "../sim/economy"
import type { Island, PlacedObject } from "../sim/state"
import { createButton } from "./button"
import { formatCoins, formatRate } from "./format"

interface Actions {
  onGoInside(type: ObjectType): void
  onUpgrade(id: number): void
  onMove(id: number): void
  onSell(id: number): void
  onClose(): void
}

/** The panel for the selected object. Returns a function that shows or hides it. */
export function createInspector(island: Island, actions: Actions): (object: PlacedObject | undefined) => void {
  let id = 0
  let type: ObjectType = "igloo"
  const panel = document.createElement("section")
  panel.className = "panel inspector"
  panel.setAttribute("aria-label", "Selected")
  panel.hidden = true

  const title = document.createElement("h2")
  const facts = document.createElement("p")
  const enter = createButton("Go inside", () => actions.onGoInside(type))
  enter.className = "primary"
  const upgrade = createButton("", () => actions.onUpgrade(id))
  const sell = createButton("", () => actions.onSell(id))
  const buttons = document.createElement("div")
  buttons.className = "actions"
  buttons.append(
    enter,
    upgrade,
    createButton("Move", () => actions.onMove(id)),
    sell,
    createButton("Close", actions.onClose),
  )
  panel.append(title, facts, buttons)
  document.body.append(panel)

  return (object) => {
    panel.hidden = object === undefined
    if (!object) return
    ;({ id, type } = object)
    const { name, kind } = catalogEntry(type)
    enter.hidden = kind !== "building"
    title.textContent = kind === "building" ? `${name}, level ${object.level}` : name

    const { income, happiness, crowding } = effects(object)
    const lines = [
      income > 0 && `Earns ${formatRate(income * island.summary.multiplier)}`,
      happiness > 0 && `Fun ${happiness}`,
      crowding > 0 && `Crowding ${crowding}`,
    ]
    facts.textContent = lines.filter(Boolean).join(" · ")

    const cost = upgradeCost(object)
    upgrade.hidden = cost === undefined
    if (cost !== undefined) {
      upgrade.textContent = `Upgrade: ${formatCoins(cost)}`
      upgrade.disabled = !island.canAfford(cost)
    }
    sell.textContent = `Sell: +${formatCoins(refund(object))}`
  }
}
