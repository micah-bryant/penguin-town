import { expect, test, vi } from "vitest"
import { entranceOf } from "../../src/render/assets"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false })) // which reads the page's address

test("the way out is in the doorway, between the points of the aisle just outside and inside it", () => {
  const aisle = [5, 3, 2, 0, -4].map((z) => ({ x: 1, y: 0.5, z }))
  expect(entranceOf({ aisle })).toEqual({ x: 1, y: 1.3, z: 2.5 })
})
