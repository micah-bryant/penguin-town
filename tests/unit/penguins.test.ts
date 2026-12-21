import * as THREE from "three"
import { expect, test } from "vitest"
import type { Limb, LimbName } from "../../src/render/assets"
import { PenguinLayer } from "../../src/render/penguins"

const limb = (name: LimbName): Limb => ({
  name,
  joint: new THREE.Vector3(),
  geometry: new THREE.BufferGeometry(),
  material: new THREE.MeshBasicMaterial({ vertexColors: true }),
})

test("only the penguins that are Santa wear his suit, and the suit is drawn once for each of them", () => {
  // Penguins 1 and 3 are Santa.
  const draws = [0.5, 0.01, 0.5, 0.01, 0.5]
  const layer = new PenguinLayer([limb("penguin"), limb("santa")], 5, () => draws.shift()!)
  const [body, suit] = layer.group.children as THREE.InstancedMesh[]
  expect(suit!.instanceMatrix.count).toBe(2)

  const where = { x: 0, y: 0, z: 0, heading: 0 }
  const position = new THREE.Matrix4()
  for (let i = 0; i < 4; i++) layer.place(i, { ...where, x: i }, "stand", 0, 0)
  layer.show(4)
  expect(body!.count).toBe(4)
  expect(suit!.count).toBe(2)
  // Each Santa's suit is where he is.
  for (const [slot, penguin] of [1, 3].entries()) {
    suit!.getMatrixAt(slot, position)
    expect(new THREE.Vector3().setFromMatrixPosition(position).x).toBeCloseTo(penguin)
  }
  layer.show(2)
  expect(suit!.count).toBe(1)
})

test("hiding a Santa hides his suit, and hiding anyone else leaves it alone", () => {
  // Penguin 1 is Santa.
  const draws = [0.5, 0.01, 0.5]
  const layer = new PenguinLayer([limb("penguin"), limb("santa")], 3, () => draws.shift()!)
  const [, suit] = layer.group.children as THREE.InstancedMesh[]
  for (let i = 0; i < 3; i++) layer.place(i, { x: i, y: 0, z: 0, heading: 0 }, "stand", 0, 0)
  const size = () => {
    const matrix = new THREE.Matrix4()
    suit!.getMatrixAt(0, matrix)
    return new THREE.Vector3().setFromMatrixScale(matrix).length()
  }
  layer.hide(2)
  expect(size()).toBeGreaterThan(0)
  layer.hide(1)
  expect(size()).toBe(0)
})

test("with no Santa, no suit is drawn", () => {
  const layer = new PenguinLayer([limb("penguin"), limb("santa")], 5, () => 1)
  const [, suit] = layer.group.children as THREE.InstancedMesh[]
  layer.show(5)
  expect(suit!.count).toBe(0)
})
