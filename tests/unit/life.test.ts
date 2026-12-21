import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { bringToLife } from "../../src/life"
import type { Limb, Model } from "../../src/render/assets"
import type { View } from "../../src/render/scene"
import { Island } from "../../src/sim/state"

vi.mock("../../src/render/snowfall", () => ({ createSnowfall: () => ({ snow: new THREE.Group(), fall: () => {} }) }))

beforeEach(() => {
  vi.stubGlobal("matchMedia", () => ({ matches: false }))
  // The same outings every time: a fixed sequence, from the Park-Miller generator.
  let state = 1
  vi.spyOn(Math, "random").mockImplementation(() => (state = (state * 48271) % 2147483647) / 2147483647)
})
afterEach(() => {
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

/** Where each of the things drawn stands, and which way is up for it. */
function standing(mesh: THREE.InstancedMesh) {
  return Array.from({ length: mesh.count }, (_, i) => {
    const matrix = new THREE.Matrix4()
    mesh.getMatrixAt(i, matrix)
    const at = new THREE.Vector3().setFromMatrixPosition(matrix)
    return { at, up: new THREE.Vector3().setFromMatrixColumn(matrix, 1).normalize() }
  })
}

test("a penguin skating up a ramp leans with its board, and stands on top of it", () => {
  const model: Model = { geometry: new THREE.BufferGeometry(), materials: [new THREE.MeshBasicMaterial()] }
  const body = { name: "penguin", joint: new THREE.Vector3(), geometry: model.geometry, material: model.materials[0]! }
  const scene = new THREE.Scene()
  const island = new Island()
  island.place("skatePark", { x: 21, z: 21, rotation: 1 })
  const advance = bringToLife(island, { scene } as View, [body as Limb], { pet: model, tube: model })
  const crowd = scene.children[0]!.children
  const [penguins, boards] = [crowd[0], crowd.at(-1)] as [THREE.InstancedMesh, THREE.InstancedMesh]
  let steep = 0
  for (let frame = 0; frame < 3000; frame++) {
    advance(0.05)
    const riders = standing(penguins)
    for (const board of standing(boards).filter(({ up }) => up.y < 0.7)) {
      steep++
      const feet = board.at.clone().addScaledVector(board.up, 0.035) // the thickness of the board
      const rider = riders.toSorted((a, b) => a.at.distanceTo(feet) - b.at.distanceTo(feet))[0]!
      expect(rider.at.distanceTo(feet)).toBeLessThan(0.03)
      expect(rider.up.dot(board.up)).toBeGreaterThan(0.9)
    }
  }
  expect(steep).toBeGreaterThan(10)
})
