import { expect, test } from "vitest"
import { POSES, snowballAt, STANDING } from "../../src/render/poses"
import type { Pose } from "../../src/sim/pose"

test.each(Object.keys(POSES) as Pose[])("%s only ever moves a penguin by believable amounts", (pose) => {
  const most = { turn: 0, distance: 0, angle: 0 }
  for (let time = 0; time < 30; time += 0.01) {
    const stance = { ...STANDING }
    POSES[pose](time, stance)
    const { turn, lift, leftStep, rightStep, stretch, ...angles } = stance
    most.turn = Math.max(most.turn, Math.abs(turn)) // which stays "not a number" once it is
    most.distance = Math.max(most.distance, ...[lift, leftStep, rightStep, stretch].map(Math.abs))
    most.angle = Math.max(most.angle, ...Object.values(angles).map(Math.abs))
  }
  expect(most.turn).toBeLessThan(Infinity)
  expect(most.distance).toBeLessThanOrEqual(0.15)
  expect(most.angle).toBeLessThan(2.4)
})

test("a snowball is picked up, flies over and lands where the other penguin stands", () => {
  const distance = 3
  expect(snowballAt(0, distance)).toBeUndefined()
  let last = snowballAt(1.06, distance)! // just thrown
  let highest = 0
  for (let time = 1.07; time < 1.59; time += 0.01) {
    const ball = snowballAt(time, distance)!
    expect(ball.ahead).toBeGreaterThan(last.ahead)
    highest = Math.max(highest, ball.up)
    last = ball
  }
  expect(last.ahead).toBeCloseTo(distance, 0)
  expect(highest).toBeGreaterThan(0.6)
  expect(snowballAt(2, distance)).toBeUndefined()
})

test("a snowball thrown at a height of its own goes up over a wall and hits it there", () => {
  const [distance, hitUp] = [3, 1]
  expect(snowballAt(1.59, distance, hitUp)!.up).toBeCloseTo(hitUp, 0)
  expect(snowballAt(1.7, distance, hitUp)).toMatchObject({ ahead: distance, up: hitUp })
  expect(snowballAt(1.3, distance, hitUp)!.up).toBeGreaterThan(snowballAt(1.3, distance)!.up + 0.3)
})
