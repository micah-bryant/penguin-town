import type { Hangout } from "./plan"
import type { Rest, Walker } from "./walkers"

/** How long penguins sit in the boat before it leaves, at least, and how long after it is back each gets out. */
const SETTLING = 1.5
const GETTING_OUT = { wheel: 1, stern: 3, tube: 0.5 }

/** Whether something to do is in the boat, or on its tube. */
export const isBoatTrip = ({ steps }: Hangout) => steps.some(({ stay }) => stay?.aboard !== undefined)

/** Where in the boat or behind it a penguin sits right now, if it does. */
const partOf = ({ outing }: Walker) => outing!.hangout.steps[outing!.step]!.stay?.aboard

/** Those in the Dock's boat and on its tube, who set off together and stay at that step until the boat is back. */
export class Crew {
  readonly #rideSeconds: number
  /** How many seconds ago the boat left, while it is out. */
  sailing: number | undefined
  /** The stays of those who have been on a ride, and are about to get out. */
  readonly #back = new WeakSet<Rest>()

  /** A ride takes `rideSeconds`; the boat stays at the pier if that is 0. */
  constructor(rideSeconds: number) {
    this.#rideSeconds = rideSeconds
  }

  /**
   * The boat leaves once there is a penguin at its wheel and one on its tube. It waits while anyone is still getting in
   * or out, and whoever is in it by then comes along. Back at the pier they get out, one after another.
   */
  advance(seconds: number, walkers: readonly Walker[]) {
    if (this.sailing !== undefined) {
      this.sailing += seconds
      if (this.sailing >= this.#rideSeconds) this.sailing = undefined
      return
    }
    if (this.#rideSeconds === 0) return
    const crew = walkers.filter(({ outing }) => outing && outing.step >= 0 && isBoatTrip(outing.hangout))
    const isReady = ({ rest }: Walker) => rest !== undefined && rest.time > SETTLING && !this.#back.has(rest)
    const parts = crew.map((walker) => (isReady(walker) ? partOf(walker) : undefined))
    if (parts.includes(undefined) || !parts.includes("wheel") || !parts.includes("tube")) return
    this.sailing = 0
    for (const [i, { rest }] of crew.entries()) {
      rest!.seconds = rest!.time + this.#rideSeconds + GETTING_OUT[parts[i]!]
      this.#back.add(rest!)
    }
  }
}
