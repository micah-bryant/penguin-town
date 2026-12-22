import * as THREE from "three"
import { expect, test, vi } from "vitest"
import type { Model } from "../../src/render/assets"
import { createPicker } from "../../src/render/town"
import { catalogEntry, THING_TYPES, type ThingType } from "../../src/sim/catalog"
import { roomBehind } from "../../src/sim/rooms"

// A town of one building with a place to the south of it, and a tree to the north.
vi.mock("../../src/sim/town", () => ({
  baseOf: () => 0,
  TOWN: [
    { type: "igloo", x: 0, z: 0, turn: 0, size: 1 },
    { type: "dock", x: 0, z: 5, turn: 0, size: 1 },
    { type: "pineTree", x: 0, z: -5, turn: 0, size: 1 },
  ],
}))

/** What is picked in the middle of the screen, looking level along the ground from a point. */
function pickedFrom(x: number, z: number) {
  const sides = Array.from({ length: 6 }, () => new THREE.MeshBasicMaterial())
  const box: Model = { geometry: new THREE.BoxGeometry(2, 2, 2), materials: sides }
  const models = { igloo: box, dock: box, pineTree: box } as Record<ThingType, Model>
  const camera = new THREE.PerspectiveCamera()
  camera.position.set(x, 0.5, z)
  camera.lookAt(0, 0.5, 0)
  const canvas = { getBoundingClientRect: () => ({ left: 0, top: 0, width: 100, height: 100 }) } as HTMLCanvasElement
  return createPicker(models, camera, canvas)(50, 50)
}

test("the manhole leads to the pool below it, and no other prop leads anywhere", () => {
  expect(THING_TYPES.filter((type) => catalogEntry(type).kind === "prop" && roomBehind(type))).toEqual(["manhole"])
  expect(roomBehind("manhole")).toBe("undergroundPool")
})

test("a building can be picked past a tree, but not through a place that stands in front of it", () => {
  expect(pickedFrom(10, 0)).toBe("igloo")
  expect(pickedFrom(0, -10)).toBe("igloo")
  expect(pickedFrom(0, 10)).toBeUndefined()
})
