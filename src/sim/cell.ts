import { currentStep, type Walker } from "./cast"
import type { Activity } from "./rooms"

// The cell of the Command Room. Its guard nods off over a game, and the one inside looks out meanwhile. Then the guard wakes with a
// start, and the other one hums as if nothing had been.

/** In seconds: how long all of it takes, when it begins, how long the guard sleeps, when it has got over its fright, and when the
 * other one starts and stops looking out. */
const NAP = { round: 46, first: 9, wakes: 24, calm: 26.5, peeks: 3, hides: 23.4 }

export function watchCell(clock: number, spots: ReadonlyMap<Walker, { activity: Activity; heading: number }>) {
  const t = (clock + NAP.first) % NAP.round
  for (const [walker, { activity, heading }] of spots) {
    if (!walker.rest) continue
    if (activity === "jailer") {
      const pose = t < NAP.wakes ? "doze" : t < NAP.calm ? "gasp" : "sit"
      if (pose === "doze" && walker.rest.pose !== pose) walker.rest.time = 0 // so that its bubble shows each time
      walker.rest.pose = pose
      currentStep(walker)!.stay!.bubble = t < NAP.wakes ? "💤" : undefined
    } else if (activity === "prisoner") {
      const isPeeking = t > NAP.peeks && t < NAP.hides
      walker.rest.pose = isPeeking ? "peek" : "sway"
      walker.heading = heading + (isPeeking ? 0 : Math.PI * 0.8)
    }
  }
}
