import * as THREE from "three"
import { expect, test } from "vitest"
import type { Model } from "../../src/render/assets"
import { centerOf, ObjectLayer, PINE_OFFSET, PINE_SIZES, standAt } from "../../src/render/objects"
import { PlacementGuide } from "../../src/render/placement"
import { OBJECT_TYPES, type ObjectType } from "../../src/sim/catalog"
import { GRID_SIZE } from "../../src/sim/grid"
import { Island } from "../../src/sim/state"
import { trianglesOf } from "./glb"

const EVERY_TILE = Array.from({ length: GRID_SIZE ** 2 }, (_, i) => ({
  x: i % GRID_SIZE,
  z: Math.floor(i / GRID_SIZE),
  rotation: 0 as const,
}))

/** How something stands at a spot: how far off its middle, how it is turned and how big it is. */
function standing(type: ObjectType, spot: (typeof EVERY_TILE)[number]) {
  const target = new THREE.Object3D()
  standAt(type, spot, target)
  const { x, y, z } = target.position.clone().sub(centerOf(type, spot, new THREE.Vector3()))
  return { x, y, z, turn: target.quaternion.toArray(), size: target.scale.toArray() }
}

test("a pine is turned, moved and sized a little differently on each tile, the same every time and within bounds", () => {
  const pines = EVERY_TILE.map((spot) => standing("pineTree", spot))
  expect(EVERY_TILE.map((spot) => standing("pineTree", spot))).toEqual(pines)
  const [smallest, largest] = PINE_SIZES
  for (const { x, y, z, size } of pines) {
    expect(Math.hypot(x, z)).toBeLessThanOrEqual(PINE_OFFSET)
    expect(y).toBe(0)
    expect(size).toEqual([size[0], size[0], size[0]])
    expect(size[0]).toBeGreaterThanOrEqual(smallest)
    expect(size[0]).toBeLessThanOrEqual(largest)
  }
  // Spread over the whole of what is allowed, in every direction, so no pattern shows.
  const sizes = pines.map(({ size }) => size[0]!)
  expect(Math.min(...sizes)).toBeLessThan(smallest + 0.01)
  expect(Math.max(...sizes)).toBeGreaterThan(largest - 0.01)
  for (const side of [-1, 1])
    for (const axis of ["x", "z"] as const)
      expect(Math.max(...pines.map((pine) => side * pine[axis]))).toBeGreaterThan(PINE_OFFSET * 0.9)
  const eighths = pines.map(({ turn: [, y, , w] }) => Math.floor((Math.atan2(y!, w!) / Math.PI) * 8 + 8) % 8)
  expect(new Set(eighths).size).toBe(8)
  expect(new Set(pines.map((pine) => JSON.stringify(pine))).size).toBe(pines.length)
})

/** The same model for everything. */
const allLike = (model: Model) =>
  Object.fromEntries(OBJECT_TYPES.map((type) => [type, model])) as Record<ObjectType, Model>
const EMPTY: Model = { geometry: new THREE.BufferGeometry(), materials: [] }

test("a pine is drawn the same whatever is placed next to it, and nothing else is moved off its tiles", () => {
  const layer = new ObjectLayer(allLike(EMPTY))
  const island = new Island()
  const spot = { x: 20, z: 20, rotation: 0 } as const
  island.place("pineTree", spot)
  layer.update(island)
  const drawn = () => {
    const matrix = new THREE.Matrix4()
    ;(layer.group.children[0] as THREE.InstancedMesh).getMatrixAt(0, matrix)
    return matrix.toArray()
  }
  const alone = drawn()
  island.place("pineTree", { ...spot, x: 21 })
  island.place("igloo", { ...spot, z: 21 })
  layer.update(island)
  expect(drawn()).toEqual(alone)
  for (const type of OBJECT_TYPES.filter((each) => each !== "pineTree"))
    expect(standing(type, spot), type).toEqual({ x: 0, y: 0, z: 0, turn: [0, 0, 0, 1], size: [1, 1, 1] })
})

test("a pine in hand shows just as it will stand once placed", () => {
  const spot = { x: 20, z: 20, rotation: 1 } as const
  const island = new Island()
  island.place("pineTree", spot)
  const layer = new ObjectLayer(allLike(EMPTY))
  layer.update(island)
  const placed = new THREE.Matrix4()
  ;(layer.group.children[0] as THREE.InstancedMesh).getMatrixAt(0, placed)
  const guide = new PlacementGuide(allLike(EMPTY))
  guide.showGhost("pineTree", spot, true)
  const ghost = guide.group.children[0]!
  ghost.updateMatrix()
  for (const [i, value] of ghost.matrix.toArray().entries()) expect(value).toBeCloseTo(placed.elements[i]!, 5)
})

/** How far a model, or one part of it, reaches from its middle, seen from above. */
const reach = (name: string, part?: string) =>
  Math.max(...trianglesOf(name, part).flatMap((corners) => corners.map(([x, , z]) => Math.hypot(x, z))))

test("a pine never reaches a penguin on the next tile, not even its flippers or Santa's sack", () => {
  const farthest = PINE_OFFSET + PINE_SIZES[1] * Math.max(reach("pineTree"), reach("holiday/pineTree"))
  // His sack is the farthest any part of a penguin is from its middle.
  expect(farthest + reach("holiday/penguin", "santa")).toBeLessThanOrEqual(1)
})

test("pointing at the middle of a pine's tile picks that pine, wherever on the tile it stands", () => {
  // The side, the top and the bottom of a cone each have a material.
  const materials = Array.from({ length: 3 }, () => new THREE.MeshBasicMaterial())
  const cone: Model = { geometry: new THREE.ConeGeometry(0.4, 1.2).translate(0, 0.6, 0), materials }
  const layer = new ObjectLayer(allLike(cone))
  const island = new Island()
  for (let x = 14; x < 32; x++) for (let z = 14; z < 32; z++) island.place("pineTree", { x, z, rotation: 0 })
  layer.update(island)
  const down = new THREE.Vector3(0, -1, 0)
  for (const { id, type, ...spot } of island.objects) {
    const above = centerOf(type, spot, new THREE.Vector3()).setY(10)
    expect(layer.hit(new THREE.Raycaster(above, down)), `${spot.x}, ${spot.z}`).toBe(id)
  }
})
