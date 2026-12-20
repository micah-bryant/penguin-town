import type { Summary } from "../sim/economy"
import { createButton } from "./button"
import { formatCoins, formatRate } from "./format"

interface Hud {
  showCoins(coins: number): void
  showSummary(summary: Summary): void
}

/** Coins, income and happiness. Opening the happiness line explains what drives it. */
export function createHud(onOpenMenu: () => void): Hud {
  const hud = document.createElement("section")
  hud.className = "panel hud"
  hud.setAttribute("aria-label", "Island")

  const coins = document.createElement("strong")
  const income = document.createElement("span")
  const money = document.createElement("p")
  money.append(coins, income)

  const details = document.createElement("details")
  const happiness = document.createElement("summary")
  const meter = document.createElement("progress")
  meter.max = 100
  meter.setAttribute("aria-label", "Happiness")
  const label = document.createElement("span")
  happiness.append(label, meter)
  const reasons = document.createElement("ul")
  const [fun, crowding, effect] = [0, 1, 2].map(() => reasons.appendChild(document.createElement("li")))
  const tip = document.createElement("p")
  tip.textContent = "Shops make an island crowded. Igloos, rinks, the dojo, the lighthouse and decorations cheer it up."
  details.append(happiness, reasons, tip)

  hud.append(money, details, createButton("Island menu", onOpenMenu))
  document.body.append(hud)

  return {
    showCoins(amount) {
      coins.textContent = `${formatCoins(amount)} coins`
    },
    showSummary(summary) {
      income.textContent = `+${formatRate(summary.incomePerMinute)}`
      const percent = Math.round(summary.happiness)
      label.textContent = `Happiness ${percent}%`
      meter.value = percent
      fun!.textContent = `Fun: ${summary.fun}`
      crowding!.textContent = `Crowding: ${summary.crowding}`
      effect!.textContent = `Income: ${Math.round(summary.multiplier * 100)}% of normal`
    },
  }
}
