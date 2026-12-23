import { expect, test } from "vitest"
import type { Point3 } from "../../src/sim/plan"
import { wayThrough } from "../../src/sim/ways"

const at = (x: number, z: number, y = 0): Point3 => ({ x, y, z })
const aisle = [at(0, 0), at(4, 0), at(8, 0)]

/** How near a way from one place to another comes to a point. */
function nearestOn(way: Point3[], { x, z }: Point3): number {
  const distances = way.slice(1).flatMap((to, i) => {
    const from = way[i]!
    return Array.from({ length: 101 }, (_, k) =>
      Math.hypot(from.x + ((to.x - from.x) * k) / 100 - x, from.z + ((to.z - from.z) * k) / 100 - z),
    )
  })
  return Math.min(...distances)
}

test("the way goes along the aisle, from where it is nearest to one place to where it is nearest to the other", () => {
  expect(wayThrough({ aisle }, at(0.5, 1), at(7, 1))).toEqual(aisle)
  expect(wayThrough({ aisle }, at(7, 1), at(3, 1))).toEqual([at(8, 0), at(4, 0)])
  expect(wayThrough({ aisle }, at(7, 1))).toEqual(aisle.toReversed()) // out of the door
})

test.each([
  ["right in the way", at(4, 1.5)],
  ["a little to the left", at(3.7, 1.5)],
  ["a little to the right", at(4.3, 1.5)],
])("the way there and back goes around a table that stands %s", (_, middle) => {
  const [seat, tables] = [at(4, 3), [{ ...middle, radius: 0.6 }]]
  for (const way of [
    [...wayThrough({ aisle, tables }, at(4, 0), seat), seat],
    [seat, ...wayThrough({ aisle, tables }, seat)],
  ])
    expect(nearestOn(way, middle)).toBeGreaterThan(0.6)
})

test("a table beside the way, before it or beyond it changes nothing", () => {
  const seat = at(4, 3)
  const tables = [at(2, 1.5), at(4, 5), at(4, -2)].map(({ x, y, z }) => ({ x, y, z, radius: 0.6 }))
  expect(wayThrough({ aisle, tables }, at(4, 0), seat)).toEqual(wayThrough({ aisle }, at(4, 0), seat))
})

test("a place on a stage is reached by its nearest stairs, and left by them", () => {
  const stairs = [
    [at(3, 1), at(3, 2, 0.5)],
    [at(7, 1), at(7, 2, 0.5)],
  ]
  expect(wayThrough({ aisle, stairs }, at(0, 0), at(6.5, 3, 0.5)).slice(-2)).toEqual(stairs[1])
  expect(wayThrough({ aisle, stairs }, at(3.5, 3, 0.5)).slice(0, 2)).toEqual(stairs[0]!.toReversed())
})

test("where the aisle ends in a ring, the way goes the shorter way round, also from the door", () => {
  const [door, top, right, bottom, left] = [at(0, -6), at(0, -4), at(3, 0), at(0, 4), at(-3, 0)]
  const ring = [door, top, right, bottom, left, top]
  expect(wayThrough({ aisle: ring }, right, left)).toHaveLength(3)
  expect(wayThrough({ aisle: ring }, top, left)).toEqual([top, left])
  expect(wayThrough({ aisle: ring }, left, top)).toEqual([left, top])
  expect(wayThrough({ aisle: ring }, at(-0.1, 4.1), top)).toHaveLength(3)
  expect(wayThrough({ aisle: ring }, door, left)).toEqual([door, top, left])
  expect(wayThrough({ aisle: ring }, left)).toEqual([left, top, door])
  expect(wayThrough({ aisle: ring }, door, right)).toEqual([door, top, right])
})

test("where a ring goes up or down, it is followed only the way it goes, however long that is", () => {
  const [door, foot, head, far, top, bottom] = [at(-3, 5), at(-1, 2), at(-1, 0, 1), at(0, -1, 1), at(1, 0, 1), at(1, 2)]
  const ring = [door, foot, head, far, top, bottom, foot]
  expect(wayThrough({ aisle: ring }, foot, top)).toEqual([foot, head, far, top])
  expect(wayThrough({ aisle: ring }, bottom, top)).toEqual([bottom, foot, head, far, top])
  expect(wayThrough({ aisle: ring }, head, foot)).toEqual([head, far, top, bottom, foot])
  expect(wayThrough({ aisle: ring }, head)).toEqual([head, far, top, bottom, foot, door])
  expect(wayThrough({ aisle: ring }, top, head)).toEqual([top, far, head]) // on one floor both ways are open
  expect(wayThrough({ aisle: ring }, foot, bottom)).toEqual([foot, bottom])
})
