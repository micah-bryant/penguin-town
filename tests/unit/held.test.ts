import * as THREE from "three"
import { expect, test } from "vitest"
import { addHeld, Bits } from "../../src/render/held"
import { drawn } from "./stage"
import { atTheMiddle, doingAt } from "./walks"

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

test("the manhole is only open while a penguin holds its cover up, and closed while one waits below", () => {
  const visits = doingAt(atTheMiddle("manhole"))
  const depths = visits.flatMap(({ steps }) => steps.filter(({ gait, stay }) => (stay?.pose ?? gait) === "peek"))
  expect(Math.min(...depths.map(({ y }) => y))).toBeLessThan(-0.52) // all of a penguin is below by then, its hat too
  let open = 0
  for (let y = 0.05; y > -0.6; y -= 0.01) {
    const bits = new Bits(10)
    addHeld(bits, "peek", 1, { x: 0, y, z: 0, heading: 0 })
    const heights = bits.meshes.flatMap((mesh) => drawn(mesh).map((at) => at.y))
    if (heights.length === 0) continue
    open++
    expect(Math.max(...heights), `the cover with a penguin ${-y.toFixed(2)} below`).toBeGreaterThan(0.036) // over the hole
    expect(y).toBeGreaterThan(-0.51)
  }
  expect(open).toBeGreaterThan(20)
})
