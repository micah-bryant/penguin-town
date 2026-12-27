import { CHRISTMAS } from "../christmas"
import type { Rest, Walker } from "./cast"
import { between, HELMET, REACH } from "./pose"
import type { Activity } from "./rooms"

// The Cave Mine: helmets from a trough, for as long as somebody is there, and the cart that fills up with the amber they find.

type Spots = ReadonlyMap<Walker, { activity: Activity }>

/**
 * Has whoever is at the trough put on a helmet, or put it back if that is the last thing it does there. At Christmas, when all
 * wear Santa hats, it only looks at them.
 */
export function wearHelmets(spots: Spots, isLast: (walker: Walker) => boolean) {
  if (CHRISTMAS) return
  for (const [walker, { activity }] of spots) {
    const { rest, outing } = walker
    if (activity !== "helmet" || !rest) continue
    const { hangout } = outing!
    rest.pose = isLast(walker) ? "takeOff" : "putOn"
    if (rest.pose === "takeOff") hangout.wears = rest.time < HELMET.takes ? "digger" : undefined
    else if (rest.time >= HELMET.there) hangout.wears = "digger"
  }
}

/** How many pieces of amber the cart takes with it, and when it sets out, is gone, comes back and stands again, in seconds. */
const LOAD = 7
const TRIP = { leaves: 1, gone: 6, returns: 10, stands: 15 }

/** Rolls away into the mountain once it is full, and comes back empty. */
export class OreCart {
  /** How many pieces of amber are in it. Somebody was here before. */
  amber = 1 + Math.floor(Math.random() * (LOAD - 2))
  /** How far away it is, 0 to 1. */
  away = 0
  #since: number | undefined
  /** Those who have been counted. */
  readonly #tipped = new WeakSet<Rest>()

  get isHere() {
    return this.#since === undefined
  }

  advance(clock: number, spots: Spots) {
    const bringing = [...spots].filter(([, { activity }]) => activity === "stash")
    for (const [{ rest }] of bringing) {
      if (rest?.pose !== "stand" || rest.time < REACH.there || this.#tipped.has(rest)) continue
      this.#tipped.add(rest)
      this.amber++
    }
    if (this.isHere && this.amber >= LOAD && bringing.length === 0) this.#since = clock
    if (this.#since === undefined) return
    const time = clock - this.#since
    this.away = between(time, TRIP.leaves, TRIP.gone) - between(time, TRIP.returns, TRIP.stands)
    if (time > TRIP.gone) this.amber = 0
    if (time > TRIP.stands) this.#since = undefined
  }
}
