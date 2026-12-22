import * as THREE from "three"
import { expect, test } from "vitest"
import { createGround } from "../../src/render/ground"
import { isInside } from "../../src/sim/shapes"
import { BANK, GROUNDS, heightAt, STEP, stepsOf } from "../../src/sim/town"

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
    const top = { bank: BANK.height, terrace: 3 * STEP.height }[look as string] ?? 0
    const own = heights.filter((y) => y > top - 1e-6 && y < top + 0.03)
    expect(own.length, `${look}, number ${i}`).toBeGreaterThan(0)
  }
})

test("a terrace is drawn as high as penguins on it walk, with a side to each of its steps", () => {
  const mesh = createGround()
  const rayDown = (x: number, z: number) =>
    new THREE.Raycaster(new THREE.Vector3(x, 5, z), new THREE.Vector3(0, -1, 0)).intersectObject(mesh)[0]!.point.y
  const [{ outline }] = GROUNDS.filter(({ look }) => look === "terrace") as [(typeof GROUNDS)[number]]
  expect(heightAt(-6, 4)).toBeCloseTo(0.15)
  for (const [k, step] of stepsOf(outline).entries()) {
    const [[x1, z1], [x2, z2]] = [step[0]!, step[1]!]
    // Just inside the middle of the step's edge, and from just outside it looking in.
    const [middleX, middleZ, along] = [(x1 + x2) / 2, (z1 + z2) / 2, Math.hypot(x2 - x1, z2 - z1)]
    const [inX, inZ] = [(z2 - z1) / along, -(x2 - x1) / along]
    const side = isInside(outline, [middleX + inX * 0.05, middleZ + inZ * 0.05]) ? 1 : -1
    const [x, z] = [middleX + inX * side * 0.05, middleZ + inZ * side * 0.05]
    expect(rayDown(x, z)).toBeCloseTo((k + 1) * STEP.height, 1)
    expect(Math.abs(rayDown(x, z) - heightAt(x, z))).toBeLessThan(0.01)
    const from = new THREE.Vector3(middleX - inX * side * 0.05, (k + 0.5) * STEP.height, middleZ - inZ * side * 0.05)
    const look = new THREE.Raycaster(from, new THREE.Vector3(inX * side, 0, inZ * side), 0, 0.1)
    expect(look.intersectObject(mesh).length, `the side of step ${k}`).toBeGreaterThan(0)
  }
})
