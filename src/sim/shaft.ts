import { currentStep, type Walker } from "./cast"
import type { Point3, Step } from "./plan"

// The lift by which penguins come up into a room from below: a disc in its floor, which carries one of them at a time.

/** How far from whoever stands before the lift the next one stays. */
const APART = 0.42

/** How fast it goes with somebody on it and without, in tiles a second. */
const [CARRIES, EMPTY] = [1, 1.6]

export class Shaft {
  /** How high up the disc is. */
  disc: number
  readonly #top: Point3
  readonly #bottom: Point3
  /** Whose turn it is. */
  #rider: Walker | undefined

  constructor(bottom: Point3, top: Point3) {
    this.#bottom = bottom
    this.#top = top
    this.disc = top.y
  }

  /** The same way for somebody who takes the lift at its start or its end. */
  ridden(way: readonly Point3[]): Step[] {
    const isBottom = (point?: Point3) => point === this.#bottom
    if (way.length === 1 && isBottom(way[0])) return [] // it is still down there and has found nothing to do
    return way.map((point, i): Step => {
      if (isBottom(point) && i === 0) {
        const { x, y, z } = point
        return { x, y, z, stay: { pose: "stand", seconds: Infinity, heading: 0, hidden: true } } // until the disc is there
      }
      return isBottom(point) || isBottom(way[i - 1]) ? { ...point, gait: "stand", speed: CARRIES } : point
    })
  }

  /** Whether somebody has to stay outside: right before it, or behind another one who stands there. */
  isTakenFor(walker: Walker, all: readonly Walker[]): boolean {
    if (this.#isOutside(walker)) return walker !== this.#rider
    const next = walker.outing!.hangout.steps[walker.outing!.step + 1]
    const left = (1 - walker.progress) * walker.length
    return !!next && !next.gait && isAt(next, this.#top) && left < APART && all.some((other) => this.#isOutside(other))
  }

  advance(all: readonly Walker[], seconds: number) {
    const [top, bottom] = [this.#top.y, this.#bottom.y]
    if (this.#rider && !this.#isIn(this.#rider)) this.#rider = undefined
    // Whoever is where the disc is goes first, so that it seldom moves empty.
    const outside = this.disc === top ? all.find((walker) => this.#isOutside(walker)) : undefined
    this.#rider ??= outside ?? all.find(isBelow)
    const rider = this.#rider
    if (!rider) this.disc = Math.min(top, this.disc + EMPTY * seconds)
    else if (isBelow(rider)) {
      this.disc = Math.max(bottom, this.disc - EMPTY * seconds)
      if (this.disc === bottom) rider.rest!.seconds = 0
    } else {
      const { fromY, toY, progress } = rider
      this.disc = currentStep(rider)?.gait === "stand" ? fromY + (toY - fromY) * progress : top
    }
  }

  #isOutside(walker: Walker): boolean {
    const step = currentStep(walker)
    return !walker.rest && walker.progress === 0 && step !== undefined && !step.gait && isAt(step, this.#top)
  }

  #isIn(walker: Walker): boolean {
    const { rest, fromX, fromY, fromZ } = walker
    if (rest) return isBelow(walker)
    const step = currentStep(walker)
    return [step, { x: fromX, y: fromY, z: fromZ }].some((point) => point && isAt(point, this.#top))
  }
}

const isAt = (a: Point3, b: Point3) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z) < 0.01

/** Whether somebody waits out of sight for the disc to come down to it. */
const isBelow = (walker: Walker) => {
  const stay = walker.rest && currentStep(walker)?.stay
  return stay?.hidden === true && stay.seconds === Infinity
}
