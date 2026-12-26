import { currentStep, type Walker } from "./cast"
import type { Point3 } from "./plan"
import { COOKING, READY } from "./pose"
import type { Activity } from "./rooms"

// The cook of the Pizza Parlor, whose pizzas the waiter takes from the counter to the tables. The others come from the kitchen.

type Spots = ReadonlyMap<Walker, Point3 & { activity: Activity; heading: number }>

const cookAt = (spots: Spots) => [...spots].find(([, { activity }]) => activity === "cook")

/** The first dough is in the air when the room opens, and one pizza is ready. */
export function openPizzeria(spots: Spots) {
  const [cook] = cookAt(spots) ?? []
  if (!cook) return
  cook.rest!.time = COOKING.tosses + 0.8
  currentStep(cook)!.stay!.pizzas = 2
}

/** Has the cook make another pizza as long as there is room for it. */
export function bake(spots: Spots) {
  const [cook] = cookAt(spots) ?? []
  if (!cook?.rest || cook.rest.time < COOKING.ends) return
  const stay = currentStep(cook)!.stay!
  if (stay.pizzas === READY.length) return
  stay.pizzas!++
  cook.rest.time = 0
}

/** Takes a pizza from the counter, if one is ready there and the cook isn't just putting down the next one: where it lay. */
export function takePizza(spots: Spots): Point3 | undefined {
  const [cook, post] = cookAt(spots) ?? []
  if (!cook?.rest || !post) return undefined
  const { stay } = currentStep(cook)!
  const { time } = cook.rest
  const ready = stay!.pizzas! - (time < COOKING.served ? 1 : 0)
  if (ready === 0 || (time > COOKING.back && time < COOKING.served)) return undefined
  stay!.pizzas!--
  const { side, ahead, up } = READY[ready - 1]!
  const [sin, cos] = [Math.sin(post.heading), Math.cos(post.heading)]
  return { x: post.x + sin * ahead + cos * side, y: post.y + up, z: post.z + cos * ahead - sin * side }
}
