import type { Walker } from "./cast"
import { currentStep } from "./cast"
import type { Point3, Step } from "./plan"

/** An escalator: how many steps there are between its two ends, and how many seconds each takes to be where the next one was. */
export const ESCALATOR = { steps: 10, each: 0.36 }
/** How many steps are left free behind whoever rides one. */
const FREE = 3
/** How much higher or lower the next point of a way has to be for the escalator to go there. */
const RISE = 0.5

/** Where the steps are now, from 0 at the end where they come out of the floor to 1 at the other. */
export const stepsAt = (time: number): number[] =>
  Array.from({ length: ESCALATOR.steps + 1 }, (_, k) => (k + sinceStep(time) / ESCALATOR.each) / ESCALATOR.steps)

const sinceStep = (time: number) => time % ESCALATOR.each

/** On a way, penguins stand still where it goes up or down, and wait for a step there. */
export const ridden = (from: Point3, way: readonly Point3[]): Step[] =>
  way.map((point, i) =>
    Math.abs(point.y - (way[i - 1] ?? from).y) > RISE ? { ...point, gait: "stand", speed: 0 } : point,
  )

/** Lets one of those who wait before each escalator onto the step that has just come out, `seconds` after the last look. */
export function board(all: readonly Walker[], clock: number, seconds: number) {
  if (sinceStep(clock) > seconds) return
  const riders = all.filter((walker) => !walker.rest && currentStep(walker)?.gait === "stand")
  for (const walker of riders) {
    const step = currentStep(walker)!
    if (step.speed !== 0) continue
    const isTaken = riders.some(
      (other) => other.toY === walker.toY && currentStep(other)!.speed !== 0 && other.progress < FREE / ESCALATOR.steps,
    )
    if (isTaken) continue
    step.speed = walker.length / (ESCALATOR.steps * ESCALATOR.each)
    walker.progress = sinceStep(clock) / ESCALATOR.each / ESCALATOR.steps
  }
}
