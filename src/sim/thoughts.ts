import { currentStep, type Walker } from "./cast"

/** For how many seconds a thought shows, and how long nobody has one after that: this is for watching penguins, not for reading. */
const [SHOWS, QUIET] = [3.5, 15]
/** How long after somebody has started something it can still come to think of that, in seconds. */
const FRESH = 1

/** What goes on in penguins' heads where that can't be seen, such as what they are about to order. One at a time shows it. */
export class Thoughts {
  #now: { walker: Walker; rest: Walker["rest"]; text: string } | undefined
  #since = -Infinity

  /** Who is thinking of something right now, and of what. */
  at(clock: number, all: readonly Walker[]): { walker: Walker; text: string } | undefined {
    const now = this.#now
    if (now && (clock - this.#since > SHOWS || now.walker.rest !== now.rest)) {
      this.#now = undefined
      this.#since = clock
    }
    if (!this.#now && clock - this.#since > QUIET) {
      const walker = all.find((each) => each.rest && each.rest.time < FRESH && thoughtOf(each))
      if (walker) {
        this.#now = { walker, rest: walker.rest, text: thoughtOf(walker)! }
        this.#since = clock
      }
    }
    return this.#now
  }
}

const thoughtOf = (walker: Walker) => currentStep(walker)?.stay?.bubble
