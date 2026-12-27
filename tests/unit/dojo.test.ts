import { expect, test } from "vitest"
import { Bits } from "../../src/render/held"
import { addRoomParts } from "../../src/render/roomParts"
import { type Point, surfaceOf, trianglesOf } from "./glb"
import { drawn } from "./stage"

/** How far to the front the Dojo's back wall is at a point, from the side and up. */
function backWall() {
  const lying = trianglesOf("rooms/dojo").map((corners) => corners.map(([x, y, z]): Point => [x, z, y]))
  const front = surfaceOf(lying)
  return (x: number, y: number) => front([x, -3.5, y], 0.35)
}

/** Where that light is after so many seconds. */
function lightsAt(time: number) {
  const bits = new Bits(40)
  addRoomParts(bits, "dojo", time, { all: [], lounge: undefined })
  return bits.meshes.flatMap(drawn)
}

test("in the Dojo, light runs through the cracks of the back wall on both sides of its door, and only through those", () => {
  const front = backWall()
  let [shown, hidden] = [0, 0]
  for (let time = 0; time < 18; time += 0.1) {
    const lights = lightsAt(time)
    expect(new Set(lights.map(({ x }) => Math.sign(x)))).toEqual(new Set([-1, 1]))
    for (const { x, y, z } of lights) {
      if (front(x, y) > z) hidden++
      else shown++
    }
  }
  expect(shown).toBeGreaterThan(100)
  expect(hidden).toBeGreaterThan(shown)
})
