import { expect, test } from "vitest"
import { distanceTo, isInside, round, seenFrom, smooth, type Spot, way } from "../../src/sim/shapes"

test.each([
  ["south", 0, [0, 1]],
  ["east", 90, [1, 0]],
  ["north", 180, [0, -1]],
  ["west", 270, [-1, 0]],
] as const)("something that faces %s has its front there", (_, turn, [x, z]) => {
  const [right, front] = seenFrom({ x: 5, z: 7, turn }, [5 + 2 * x, 7 + 2 * z])
  expect(right).toBeCloseTo(0)
  expect(front).toBeCloseTo(2)
})

test("the distance to a turned rectangle is from its nearest side or corner, and none inside", () => {
  const footprint = { x: 1, z: 1, width: 4, depth: 2, turn: 90 }
  expect(distanceTo(footprint, [1, 1])).toBe(0)
  expect(distanceTo(footprint, [1, 2.9])).toBeCloseTo(0) // turned, it is 4 long from north to south
  expect(distanceTo(footprint, [4, 1])).toBeCloseTo(2)
  expect(distanceTo(footprint, [5, 7])).toBeCloseTo(5) // 3 and 4 from its corner
})

test("a point is inside an outline or not, also one that bends inward", () => {
  const bent: Spot[] = [
    [0, 0],
    [4, 0],
    [4, 4],
    [2, 1],
    [0, 4],
  ]
  expect(isInside(bent, [0.5, 2])).toBe(true)
  expect(isInside(bent, [2, 2])).toBe(false)
  expect(isInside(bent, [5, 2])).toBe(false)
})

test("a way is as wide as asked all along, with round ends", () => {
  const outline = way("0,0 5,0 10,0", 2)
  for (const x of [0, 2.5, 5, 9]) {
    expect(isInside(outline, [x, 0.95]), `${x}`).toBe(true)
    expect(isInside(outline, [x, -0.95]), `${x}`).toBe(true)
    expect(isInside(outline, [x, 1.05]), `${x}`).toBe(false)
  }
  expect(isInside(outline, [10.9, 0])).toBe(true)
  expect(isInside(outline, [-0.9, 0])).toBe(true)
  expect(isInside(outline, [11.1, 0])).toBe(false)
})

test("a smooth outline goes through its points", () => {
  expect(smooth("0,0 3,0 3,-1.5")).toEqual(
    expect.arrayContaining([
      [0, 0],
      [3, 0],
      [3, -1.5],
    ]),
  )
})

test("an oval reaches as far as asked each way", () => {
  const oval = round([1, 2], 3, 1)
  expect(Math.max(...oval.map(([x]) => x))).toBeCloseTo(4)
  expect(Math.max(...oval.map(([, z]) => z))).toBeCloseTo(3)
})
