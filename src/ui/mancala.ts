import { cupsOf, Mancala, storeOf, type Turn } from "../sim/mancala"
import { GAMES } from "../sim/rooms"
import { createButton } from "./button"
import { createTableGame, NAMES } from "./tableGame"

/** How long the next bean waits before it shows where it went, in milliseconds. */
const SOWING_PACE = 90

/** How many beans lie side by side before more go on top. */
const SIDE_BY_SIDE = 14

const beanCount = (count: number) => `${count} ${count === 1 ? "bean" : "beans"}`

/** Fills a hole with beans, from the middle outwards, so that they lie still when one is added. */
function fill(hole: HTMLElement, count: number) {
  while (hole.childElementCount > count) hole.lastElementChild!.remove()
  while (hole.childElementCount < count) {
    const bean = document.createElement("i")
    const i = hole.childElementCount
    const out = 12 * Math.sqrt(i % SIDE_BY_SIDE) // as seeds sit in a sunflower
    bean.style.translate = `${(out * Math.cos(i * 2.4)).toFixed(1)}% ${(out * Math.sin(i * 2.4)).toFixed(1)}%`
    hole.append(bean)
  }
}

/** The game with cups and beans. Returns a function that opens it. */
export function createMancala(): () => void {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches
  const board = document.createElement("div")
  board.className = "beans"
  const holes: { element: HTMLElement; beans: HTMLElement; number: HTMLElement; label: string }[] = []

  /** Adds a cup or a store to the board. */
  const add = (hole: number, element: HTMLElement, label: string) => {
    const beans = document.createElement("span")
    const number = document.createElement("b")
    element.append(beans, number)
    holes[hole] = { element, beans, number, label }
    return element
  }
  for (const player of [1, 0] as const) {
    const store = document.createElement("div")
    store.className = `store ${NAMES[player].toLowerCase()}`
    store.setAttribute("role", "img")
    const row = document.createElement("div")
    row.className = `cups ${NAMES[player].toLowerCase()}`
    const cups = cupsOf(player).map((cup, i) =>
      add(
        cup,
        createButton("", () =>
          play((game) => {
            game.sow(cup)
            if (game.last) pulse(game.last)
          }),
        ),
        `${NAMES[player]}'s cup ${i + 1}`,
      ),
    )
    row.append(...(player === 1 ? cups.toReversed() : cups)) // beans go around counterclockwise
    board.append(add(storeOf(player), store, `${NAMES[player]}'s store`), row)
  }

  /** Makes the holes that got a bean stand out, one after the other. */
  const pulse = ({ sown }: Turn) => {
    if (still) return
    for (const [i, hole] of sown.entries())
      holes[hole]!.element.animate([{ scale: 1.15 }, { scale: 1 }], { duration: 250, delay: i * SOWING_PACE })
  }

  const draw = (game: Mancala) => {
    for (const [hole, { element, beans, number, label }] of holes.entries()) {
      const count = game.beansIn(hole)
      fill(beans, count)
      number.textContent = String(count)
      element.setAttribute("aria-label", `${label}: ${beanCount(count)}`)
      if (element instanceof HTMLButtonElement) element.disabled = !game.canSow(hole)
    }
    const { last, turn } = game
    const news = last?.captured ? `${NAMES[last.player]} captured ${beanCount(last.captured)}. ` : ""
    if (game.isOver) {
      const [star, moon] = [game.beansIn(storeOf(0)), game.beansIn(storeOf(1))]
      if (star === moon) return `${news}It's a draw, ${star} each.`
      return `${news}${NAMES[star > moon ? 0 : 1]} wins, ${Math.max(star, moon)} to ${Math.min(star, moon)}!`
    }
    return news + (last?.player === turn ? `${NAMES[turn]} goes again.` : `${NAMES[turn]}'s turn.`)
  }

  const { open, play } = createTableGame({
    name: GAMES.mancala,
    className: "mancala",
    rules: "End in your store to go again. End in your own empty cup to capture the beans across.",
    begin: (first) => new Mancala(first),
    board,
    draw,
  })
  return open
}
