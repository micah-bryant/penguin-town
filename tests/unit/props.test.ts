import * as THREE from "three"
import { expect, test } from "vitest"
import { PetLayer, PropLayer } from "../../src/render/props"
import { PET_COLORS } from "../../src/sim/pets"

/** The materials Three.js draws a mesh with: one for each part of its shape, or the only one for all of it. */
const drawnWith = ({ geometry, material }: THREE.Mesh) =>
  Array.isArray(material) ? geometry.groups.map(({ materialIndex }) => material[materialIndex!]) : [material]

test("a model of one part is drawn, though its shape isn't divided into parts", () => {
  const materials = [new THREE.MeshLambertMaterial()]
  expect(drawnWith(new PropLayer({ geometry: new THREE.SphereGeometry(), materials }, 1).mesh)).toEqual(materials)
})

test("a model with several parts keeps the material of each", () => {
  const geometry = new THREE.BoxGeometry() // each side is a part
  const materials = Array.from({ length: 6 }, () => new THREE.MeshLambertMaterial())
  expect(drawnWith(new PropLayer({ geometry, materials }, 1).mesh)).toEqual(materials)
})

/** A shape of one part, with nothing in it. */
const other = () => ({ geometry: new THREE.BufferGeometry(), materials: [new THREE.MeshBasicMaterial()] })

test.each([
  ["black", 7, [0, 1, 0]],
  ["orange", 5, [0, 0, 1]],
  ["blue", 0, [1, 0, 0]],
])("a %s pet has its own face: the usual one, a grumpy one or one with teeth", (_, color, faces) => {
  const pet = {
    geometry: new THREE.BoxGeometry(),
    materials: [new THREE.MeshBasicMaterial(), new THREE.MeshBasicMaterial({ vertexColors: true })],
  }
  pet.geometry.clearGroups()
  pet.geometry.addGroup(0, 3, 0)
  pet.geometry.addGroup(3, 3, 1)
  const pets = new PetLayer({ pet, petGrumpy: other(), petToothy: other() }, 1)
  pets.add({ x: 0, y: 0, z: 0, heading: 0 }, { ahead: 0, up: 0 }, color)
  expect(pets.meshes.slice(1).map(({ count }) => count)).toEqual(faces)
  expect(pets.meshes.map(({ castShadow }) => castShadow)).toEqual([true, false, false, false])
})

test("pets have fur of their own color, and the face that goes with it", () => {
  const geometry = new THREE.BufferGeometry()
  geometry.addGroup(0, 3, 0)
  geometry.addGroup(3, 3, 1)
  const materials = [new THREE.MeshBasicMaterial(), new THREE.MeshBasicMaterial({ vertexColors: true })]
  const pets = new PetLayer({ pet: { geometry, materials }, petGrumpy: other(), petToothy: other() }, PET_COLORS)
  for (let color = 0; color < PET_COLORS; color++)
    pets.add({ x: 0, y: 0, z: 0, heading: 0 }, { ahead: 0, up: 0 }, color)
  const [fur, ...faces] = pets.meshes as [THREE.InstancedMesh, ...THREE.InstancedMesh[]]
  const colors = Array.from({ length: PET_COLORS }, (_, i) => {
    const color = new THREE.Color()
    fur.getColorAt(i, color)
    return color.getHex()
  })
  expect(new Set(colors).size).toBe(PET_COLORS)
  expect(faces.map(({ count }) => count)).toEqual([PET_COLORS - 2, 1, 1]) // each has one face
  expect(faces.every(({ instanceColor }) => instanceColor === null)).toBe(true)
})
