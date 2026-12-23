import { ahead, currentStep, pick, type Walker } from "./cast"
import { type Crowd, isClear } from "./petShop"
import type { Point3 } from "./plan"

/** Where the ball lies that a pet has brought, seen from whoever throws it, how far in front of itself a pet carries it, and half
 * its size. */
export const BALL = { ahead: 0.33, side: 0.16, carried: 0.13, radius: 0.055 }
/** When a penguin is down for the ball, has it up in its flipper, and the pet sets off after it, in seconds. */
const [DOWN, UP, SETS_OFF] = [0.5, 0.65, 1.15]
/** How long each throw takes, with what the two do after it. */
const ROUND = 7
/** How far to the side it is thrown, in radians, and how far away. */
const THROWS = [0, 0.25, -0.25, 0.45, -0.45].flatMap((turn) => [2, 1.6].map((far) => ({ turn, far })))

/** Where the pet sits that has brought the ball back. */
export const seatFor = (spot: Point3 & { heading: number }): Point3 =>
  ahead(spot, spot.heading + Math.atan2(BALL.side, BALL.ahead), Math.hypot(BALL.side, BALL.ahead) + BALL.carried)

/** Has a guest throw a ball for its pet, which brings it back each time, until it has done so for `seconds`. */
export function throwBall(
  walker: Walker,
  spot: Point3 & { heading: number },
  seconds: number,
  clock: number,
  crowd: Crowd,
) {
  const { rest, pet } = walker
  if (!rest || !pet || pet.route.length > 0) return // it is on its way
  const stay = currentStep(walker)!.stay!
  const since = clock - (stay.offset ?? -Infinity)
  const throwNow = (from: number) => {
    Object.assign(rest, { pose: "throw", seconds: Infinity })
    stay.offset = clock - from
    pet.carries = undefined
    walker.heading = spot.heading
  }
  if (rest.pose === "throw") {
    if (since < UP) return
    walker.heading = stay.heading
    if (since < SETS_OFF) return
    const there = ahead(spot, stay.heading, stay.aim! - BALL.carried)
    if (Math.hypot(pet.x - there.x, pet.z - there.z) > 0.01) return void pet.route.push(there)
    pet.carries = true
    pet.route.push(seatFor(spot))
    rest.pose = "applaud"
    return
  }
  if (rest.pose === "applaud") rest.pose = "pet"
  if (since < ROUND) return
  if (rest.time > seconds && pet.carries) {
    // It picks up the ball for the last time, and takes it home.
    throwNow(0)
    rest.seconds = rest.time + UP
    return
  }
  if ([...crowd.residents.values()].some(({ playing }) => playing !== undefined)) return
  const free = THROWS.filter(({ turn, far }) => isClear(crowd, pet, [ahead(spot, spot.heading + turn, far)]))
  if (free.length === 0) return
  const { turn, far } = pick(free)
  Object.assign(stay, { heading: spot.heading + turn, aim: far })
  throwNow(pet.carries ? 0 : DOWN) // the first time it has the ball in its flippers
}
