import { across, cupsOf, Mancala, storeOf, type Turn } from "../sim/mancala"
import { createButton } from "./button"
import { createTableGame, isStill, NAMES } from "./tableGame"

/** Milliseconds from one bean to the next when a cup is sown, and how long each is on its way. */
const SOWING_PACE = 260
const FLIGHT = 520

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

/** The game with cups and beans. */
export function createMancala() {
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
        createButton("", () => table.play(cup)),
        `${NAMES[player]}'s cup ${i + 1}`,
      ),
    )
    row.append(...(player === 1 ? cups.toReversed() : cups)) // beans go around counterclockwise
    board.append(add(storeOf(player), store, `${NAMES[player]}'s store`), row)
  }

  /** The cup that was just sown, until its beans are on their way. */
  let sownFrom: number | undefined
  /** How many beans each hole has in the game. While beans are on their way, the board still shows others. */
  let counts: number[] = []
  let timer: ReturnType<typeof setTimeout> | undefined

  const show = (hole: number, count: number) => {
    fill(holes[hole]!.beans, count)
    holes[hole]!.number.textContent = String(count)
  }

  /** Moves beans from one hole to another, where they arrive a little later. */
  const carry = (from: number, to: number, count: number) => {
    const [start, end] = [holes[from]!.beans, holes[to]!.beans]
    show(from, start.childElementCount - count)
    show(to, end.childElementCount + count)
    const [a, b] = [start.getBoundingClientRect(), end.getBoundingClientRect()]
    const [x, y] = [a.x + a.width / 2 - b.x - b.width / 2, a.y + a.height / 2 - b.y - b.height / 2]
    const way = [`translate(${x}px, ${y}px)`, `translate(${x / 2}px, ${y / 2}px) scale(1.5)`, "none"] // lifted halfway
    for (const bean of Array.from(end.children).slice(-count))
      bean.animate({ transform: way }, { duration: FLIGHT, easing: "ease-in-out" })
  }

  /** Shows the last turn bean by bean: first the sowing, then what was captured or left over goes to a store. */
  const replay = ({ player, sown, captured }: Turn, cup: number) => {
    const steps = sown.map((hole) => () => carry(cup, hole, 1))
    steps.push(() => {
      const end = sown.at(-1)!
      for (const owner of [0, 1] as const)
        for (const each of cupsOf(owner)) {
          const extra = holes[each]!.beans.childElementCount - counts[each]!
          const isCaptured = captured > 0 && (each === end || each === across(end))
          if (extra > 0) carry(each, storeOf(isCaptured ? player : owner), extra)
        }
    })
    const next = () => {
      steps.shift()!()
      if (steps.length > 0) timer = setTimeout(next, steps.length > 1 ? SOWING_PACE : FLIGHT)
    }
    next()
  }

  let isTurned = false
  const draw = (game: Mancala) => {
    if (isTurned !== board.classList.contains("flipped")) {
      // Turned toward Moon, or back: the cups and rows come in the opposite order, as the eye and keyboard see them.
      isTurned = !isTurned
      const focused = document.activeElement
      for (const row of board.querySelectorAll(".cups")) row.append(...Array.from(row.children).toReversed())
      board.append(...Array.from(board.children).toReversed())
      if (focused instanceof HTMLElement && board.contains(focused)) focused.focus() // moving it took the keyboard away
    }
    clearTimeout(timer)
    for (const [hole, count] of counts.entries()) show(hole, count) // in case beans were still on their way
    counts = holes.map((_, hole) => game.beansIn(hole))
    if (game.last && sownFrom !== undefined && !isStill()) replay(game.last, sownFrom)
    else for (const [hole, count] of counts.entries()) show(hole, count)
    sownFrom = undefined
    for (const [hole, { element, label }] of holes.entries()) {
      element.setAttribute("aria-label", `${label}: ${beanCount(counts[hole]!)}`)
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

  const table = createTableGame({
    game: "mancala",
    className: "mancala",
    rules: "End in your store to go again. End in your own empty cup to capture the beans across.",
    begin: (first) => new Mancala(first),
    board,
    draw,
    apply(game, cup: number) {
      if (!game.canSow(cup)) return
      game.sow(cup)
      sownFrom = cup
    },
    isMove: (value): value is number => Number.isInteger(value),
  })
  return table
}
