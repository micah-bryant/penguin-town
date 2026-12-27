import { expect, test, vi } from "vitest"
import { entranceOf } from "../../src/render/assets"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false })) // which reads the page's address

test("the way out is in the doorway, between the points of the aisle just outside and inside it", () => {
  const aisle = [5, 3, 2, 0, -4].map((z) => ({ x: 1, y: 0.5, z }))
  expect(entranceOf({ aisle })).toEqual({ x: 1, y: 1.3, z: 2.5 })
})

test("where one comes in by a stair, the button is on that", () => {
  const aisle = [
    { x: 0, y: -1, z: 4 },
    { x: 0, y: -0.4, z: 3 },
    { x: 0, y: 0.2, z: 2 },
  ]
  expect(entranceOf({ aisle }).y).toBeCloseTo(-0.1)
})
