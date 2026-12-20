import { formatCoins } from "./format"

/** Shortest time between any two labels, in seconds. */
const LABEL_GAP = 1.1
/** Shortest time between two labels on the same building, in seconds. */
const BUILDING_GAP = 5

export interface Earner {
  id: number
  coinsPerSecond: number
  /** Where its label goes on the page, or undefined when it is behind the camera. */
  onScreen(): { left: string; top: string } | undefined
}

/** Little "+12" labels that rise from each earning building in turn, showing what it earned since its last one. */
export function createCoinPops(): (seconds: number, earners: readonly Earner[]) => void {
  const layer = document.createElement("div")
  layer.className = "coin-pops"
  layer.setAttribute("aria-hidden", "true")
  document.body.prepend(layer) // under the panels

  const earned = new Map<number, number>()
  let waited = 0
  let turn = 0
  return (seconds, earners) => {
    for (const { id, coinsPerSecond } of earners) earned.set(id, (earned.get(id) ?? 0) + coinsPerSecond * seconds)
    waited += seconds
    if (waited < Math.max(LABEL_GAP, BUILDING_GAP / earners.length)) return
    waited = 0
    const { id, onScreen } = earners[turn++ % earners.length]!
    const coins = earned.get(id)!
    const place = onScreen()
    if (coins < 1 || !place) return
    earned.delete(id)
    const label = document.createElement("span")
    label.textContent = `+${formatCoins(coins)}`
    Object.assign(label.style, place)
    label.addEventListener("animationend", () => label.remove())
    layer.append(label)
  }
}
