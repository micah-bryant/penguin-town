import * as THREE from "three"
import { expect, test } from "vitest"
import { addHeld, Bits } from "../../src/render/held"

const WHITE = 0xfdfbf2
/** Where a penguin's eyes are, over its feet and in front of its middle. */
const EYES = new THREE.Vector3(0, 0.36, 0.12)

test("a penguin that reads has the pages of its book toward its face, and the cover away from it", () => {
  const bits = new Bits(10)
  addHeld(bits, "read", 3, { x: 0, y: 0, z: 0, heading: 0 })
  const boxes = bits.meshes.find((mesh) => mesh.geometry.type === "BoxGeometry")!
  const parts = Array.from({ length: boxes.count }, (_, i) => {
    const [matrix, color] = [new THREE.Matrix4(), new THREE.Color()]
    boxes.getMatrixAt(i, matrix)
    boxes.getColorAt(i, color)
    const at = new THREE.Vector3().setFromMatrixPosition(matrix)
    // The thin side of the box is the one that is printed.
    const facing = new THREE.Vector3().setFromMatrixColumn(matrix, 1).normalize()
    return { isPage: color.getHex() === WHITE, at, facing }
  })
  const [pages, covers] = [parts.filter(({ isPage }) => isPage), parts.filter(({ isPage }) => !isPage)]
  expect([pages.length, covers.length]).toEqual([2, 2])
  for (const { at, facing } of pages) expect(facing.dot(EYES.clone().sub(at).normalize())).toBeGreaterThan(0.8)
  expect(Math.max(...pages.map(({ at }) => at.distanceTo(EYES)))).toBeLessThan(
    Math.min(...covers.map(({ at }) => at.distanceTo(EYES))),
  )
})
