import * as THREE from "three"
import { expect, test } from "vitest"
import { createSnowballs, PetLayer, PropLayer } from "../../src/render/props"

/** The materials Three.js draws a mesh with: one for each part of its shape, or the only one for all of it. */
const drawnWith = ({ geometry, material }: THREE.Mesh) =>
  Array.isArray(material) ? geometry.groups.map(({ materialIndex }) => material[materialIndex!]) : [material]

test("snowballs are drawn, though their shape isn't divided into parts", () => {
  const [material, ...others] = drawnWith(createSnowballs(3).mesh)
  expect(material).toBeInstanceOf(THREE.Material)
  expect(others).toEqual([])
})

test("a model with several parts keeps the material of each", () => {
  const geometry = new THREE.BoxGeometry() // each side is a part
  const materials = Array.from({ length: 6 }, () => new THREE.MeshLambertMaterial())
  expect(drawnWith(new PropLayer({ geometry, materials }, 1).mesh)).toEqual(materials)
})

test("pets have fur of different colors, and all the same face", () => {
  const geometry = new THREE.BufferGeometry()
  geometry.addGroup(0, 3, 0)
  geometry.addGroup(3, 3, 1)
  const materials = [new THREE.MeshBasicMaterial(), new THREE.MeshBasicMaterial({ vertexColors: true })]
  const pets = new PetLayer({ geometry, materials }, 2)
  for (const color of [0, 1]) pets.add({ x: 0, y: 0, z: 0, heading: 0 }, { ahead: 0, up: 0 }, color)
  const [fur, face] = pets.meshes as [THREE.InstancedMesh, THREE.InstancedMesh]
  const colorOf = (i: number) => {
    const color = new THREE.Color()
    fur.getColorAt(i, color)
    return color.getHex()
  }
  expect(colorOf(0)).not.toBe(colorOf(1))
  expect(face.instanceColor).toBeNull()
})
