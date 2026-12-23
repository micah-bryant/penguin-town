import * as THREE from "three"
import { expect, test } from "vitest"
import type { Model } from "../../src/render/assets"
import { createTown } from "../../src/render/town"
import { catalogEntry, THING_TYPES, type ThingType } from "../../src/sim/catalog"
import { heightAt, TOWN } from "../../src/sim/town"

/** A made-up model in two parts: one point at its middle, and one a tile in front of that and a tile up. */
function madeUp(): Model {
  const geometry = new THREE.BufferGeometry()
  const corners = [0, 0, 0, 1, 1, 1].flatMap((up) => [0, up, up])
  for (const name of ["position", "normal", "color"])
    geometry.setAttribute(name, new THREE.Float32BufferAttribute(corners, 3))
  geometry.setIndex([0, 1, 2, 3, 4, 5])
  geometry.addGroup(0, 3, 0)
  geometry.addGroup(3, 3, 1)
  return { geometry, materials: [new THREE.MeshBasicMaterial(), new THREE.MeshBasicMaterial()] }
}

/** The same points, give or take a rounding. */
const near = (points: number[][]) => points.map((point) => point.map((each) => expect.closeTo(each, 3)))

test("everything is drawn where it stands, facing its way, as large as it is, and on top of what it stands on", () => {
  const models = Object.fromEntries(THING_TYPES.map((type) => [type, madeUp()])) as Record<ThingType, Model>
  const meshes = createTown(models).children as THREE.Mesh[]
  /** Where one part of each thing of a type is drawn. */
  const drawn = (material: THREE.Material) => {
    const { index, attributes } = meshes.find((mesh) => mesh.material === material)!.geometry
    const corner = (i: number) => new THREE.Vector3().fromBufferAttribute(attributes.position!, index!.getX(i))
    return Array.from({ length: index!.count }, (_, i) => corner(i).toArray())
  }
  for (const type of new Set(TOWN.map((thing) => thing.type))) {
    const [middles, fronts]: [number[][], number[][]] = [[], []]
    for (const { x, z, turn, size, up } of TOWN.filter((thing) => thing.type === type)) {
      const angle = (turn * Math.PI) / 180
      const ground = up ?? (catalogEntry(type).inBank ? 0 : heightAt(x, z))
      // Each part is a triangle whose three corners are at one point.
      for (let k = 0; k < 3; k++) middles.push([x, ground, z])
      for (let k = 0; k < 3; k++) fronts.push([x + Math.sin(angle) * size, ground + size, z + Math.cos(angle) * size])
    }
    const [middle, front] = models[type].materials
    expect(drawn(middle!), `the middle of each ${type}`).toEqual(near(middles))
    expect(drawn(front!), `the front of each ${type}`).toEqual(near(fronts))
  }
})
