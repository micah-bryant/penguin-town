import * as THREE from "three"
import { expect, test } from "vitest"
import { createGround } from "../../src/render/ground"
import { isInside } from "../../src/sim/shapes"
import { BANK, GROUNDS } from "../../src/sim/town"

test("each way, square and bank is drawn on its own ground, to be seen from above", () => {
  const { geometry } = createGround()
  const [position, index] = [geometry.getAttribute("position"), geometry.index!]
  /** The middle of each triangle that faces up. */
  const middles: THREE.Vector3[] = []
  for (let i = 0; i < index.count; i += 3) {
    const corners = [0, 1, 2].map((k) => new THREE.Vector3().fromBufferAttribute(position, index.getX(i + k)))
    const triangle = new THREE.Triangle(...(corners as [THREE.Vector3, THREE.Vector3, THREE.Vector3]))
    if (triangle.getNormal(new THREE.Vector3()).y > 0.9) middles.push(triangle.getMidpoint(new THREE.Vector3()))
  }
  for (const [i, { look, outline }] of GROUNDS.entries()) {
    const heights = middles.filter(({ x, z }) => isInside(outline, [x, z])).map(({ y }) => y)
    const isBank = look === "bank"
    const own = heights.filter((y) => (isBank ? Math.abs(y - BANK.height) < 1e-6 : y > 0 && y < 0.03))
    expect(own.length, `${look}, number ${i}`).toBeGreaterThan(0)
  }
})
