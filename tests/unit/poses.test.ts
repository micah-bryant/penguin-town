import { expect, test } from "vitest"
import { POSES, snowballAt, STANDING } from "../../src/render/poses"
import type { Pose } from "../../src/sim/pose"

test.each(Object.keys(POSES) as Pose[])("%s only ever moves a penguin by believable amounts", (pose) => {
  for (let time = 0; time < 20; time += 0.01) {
    const stance = { ...STANDING }
    POSES[pose](time, stance)
    const { turn, lift, leftStep, rightStep, stretch, ...angles } = stance
    expect(Number.isFinite(turn)).toBe(true)
    for (const distance of [lift, leftStep, rightStep, stretch]) expect(Math.abs(distance)).toBeLessThanOrEqual(0.15)
    for (const angle of Object.values(angles)) expect(Math.abs(angle)).toBeLessThan(2.4)
  }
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
