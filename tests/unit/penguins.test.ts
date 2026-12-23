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
  layer.show()
  expect(body!.count).toBe(4)
  expect(suit!.count).toBe(2)
  // Each Santa's suit is where he is.
  for (const [slot, penguin] of [1, 3].entries()) {
    suit!.getMatrixAt(slot, position)
    expect(new THREE.Vector3().setFromMatrixPosition(position).x).toBeCloseTo(penguin)
  }
})

/** The feathers, which have no color yet. */
const plain = { ...limb("penguin"), material: new THREE.MeshBasicMaterial() }

test("only penguins in view are drawn, each in its own color", () => {
  const layer = new PenguinLayer([plain], 3, () => 1)
  const [body] = layer.group.children as THREE.InstancedMesh[]
  const draw = (inView: boolean[]) => {
    layer.clear()
    for (const [i, isSeen] of inView.entries()) layer.place(i, { x: i, y: 0, z: 0, heading: 0 }, "stand", 0, 1, isSeen)
    layer.show()
    return Array.from({ length: body!.count }, (_, slot) => {
      const [matrix, color] = [new THREE.Matrix4(), new THREE.Color()]
      body!.getMatrixAt(slot, matrix)
      body!.getColorAt(slot, color)
      return { x: new THREE.Vector3().setFromMatrixPosition(matrix).x, color: color.getHex() }
    })
  }
  const all = draw([true, true, true])
  expect(all.map(({ x }) => x)).toEqual([0, 1, 2])
  expect(new Set(all.map(({ color }) => color)).size).toBe(3)
  expect(draw([false, true, true])).toEqual(all.slice(1))
  expect(draw([true, true, true])).toEqual(all)
})

test("with no Santa, no suit is drawn", () => {
  const layer = new PenguinLayer([limb("penguin"), limb("santa")], 5, () => 1)
  const [, suit] = layer.group.children as THREE.InstancedMesh[]
  for (let i = 0; i < 5; i++) layer.place(i, { x: i, y: 0, z: 0, heading: 0 }, "stand", 0, 0)
  layer.show()
  expect(suit!.count).toBe(0)
})

test("a penguin out of view goes on turning, and forgets how it stood when others come in its place", () => {
  const layer = new PenguinLayer([plain], 1, () => 1)
  const [body] = layer.group.children as THREE.InstancedMesh[]
  /** Which way it faces so long after it was told to face another way. */
  const facing = (heading: number, seconds: number, isSeen = true) => {
    layer.clear()
    layer.place(0, { x: 0, y: 0, z: 0, heading }, "stand", 0, seconds, isSeen)
    const matrix = new THREE.Matrix4()
    body!.getMatrixAt(0, matrix)
    return new THREE.Euler().setFromRotationMatrix(matrix, "YXZ").y
  }
  expect(facing(0, 1)).toBeCloseTo(0)
  facing(1, 1, false)
  expect(facing(1, 0)).toBeCloseTo(1)
  expect(facing(-1, 0)).toBeCloseTo(1) // no time to turn
  layer.forget()
  expect(facing(-1, 0)).toBeCloseTo(-1)
})

test("a penguin's feathers cast its shadow, and what lies close on them doesn't", () => {
  const layer = new PenguinLayer([plain, limb("penguin"), limb("leftFoot")], 1, () => 1)
  expect(layer.group.children.map(({ castShadow }) => castShadow)).toEqual([true, false, false])
})

test("a penguin far away is drawn from the simple limbs instead, but Santa always whole", () => {
  const draws = [0.5, 0.01] // the second one is Santa
  const layer = new PenguinLayer([limb("penguin"), limb("santa")], 2, () => draws.shift()!, [limb("penguin")])
  const drawn = (isFar: boolean) => {
    layer.clear()
    for (const i of [0, 1]) layer.place(i, { x: i, y: 0, z: 0, heading: 0 }, "stand", 0, 0, true, isFar)
    layer.show()
    return (layer.group.children as THREE.InstancedMesh[]).map(({ count }) => count)
  }
  expect(drawn(false)).toEqual([2, 1, 0])
  expect(drawn(true)).toEqual([1, 1, 1])
})
