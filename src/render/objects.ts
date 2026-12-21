import * as THREE from "three"
import { type ObjectType } from "../sim/catalog"
import { footprint, GRID_SIZE, type Spot } from "../sim/grid"
import type { Island, PlacedObject } from "../sim/state"
import type { Model } from "./assets"
import { ClockScreens } from "./clock"

const UP = new THREE.Vector3(0, 1, 0)

/** World position of the middle of an object's footprint. */
export function centerOf(type: ObjectType, { x, z, rotation }: Spot, target: THREE.Vector3): THREE.Vector3 {
  const { width, depth } = footprint(type, rotation)
  return target.set(x + width / 2 - GRID_SIZE / 2, 0, z + depth / 2 - GRID_SIZE / 2)
}

/** How far from the middle of its tile a pine can stand, and its smallest and largest size, compared with the model. */
export const PINE_OFFSET = 0.19
export const PINE_SIZES = [0.8, 1.1] as const

/** Numbers from 0 to 1, as if at random, but always the same for a tile. */
function luckOf(x: number, z: number, count: number): number[] {
  return Array.from({ length: count }, (_, i) => {
    let bits = Math.imul(x + 1, 0x9e3779b1) ^ Math.imul(z + 1, 0x85ebca6b) ^ Math.imul(i + 1, 0xc2b2ae35)
    bits = Math.imul(bits ^ (bits >>> 15), 0x2c1b3c6d)
    bits = Math.imul(bits ^ (bits >>> 12), 0x297a2d39)
    return ((bits ^ (bits >>> 15)) >>> 0) / 2 ** 32
  })
}

/**
 * Moves something to where it stands at a spot, turned as it is. No two pines are quite alike, or a forest would show
 * the tiles it is planted on: each is turned, moved and sized a little differently, worked out from its tile alone, so
 * that it never changes while it stands there.
 */
export function standAt(type: ObjectType, spot: Spot, target: THREE.Object3D) {
  centerOf(type, spot, target.position)
  let angle = (spot.rotation * Math.PI) / 2
  let size = 1
  if (type === "pineTree") {
    const [turned, towards, away, big] = luckOf(spot.x, spot.z, 4) as [number, number, number, number]
    angle += turned * Math.PI * 2
    target.position.x += Math.cos(towards * Math.PI * 2) * away * PINE_OFFSET
    target.position.z += Math.sin(towards * Math.PI * 2) * away * PINE_OFFSET
    size = THREE.MathUtils.lerp(...PINE_SIZES, big)
  }
  target.quaternion.setFromAxisAngle(UP, angle)
  target.scale.setScalar(size)
}

/** Draws every placed object, using one instanced mesh per type, and one more for the time on its clocks if it has any. */
export class ObjectLayer {
  readonly group = new THREE.Group()
  /** Left out of the drawing, for an object that is being moved. */
  hiddenId: number | undefined
  readonly #meshes = new Map<ObjectType, THREE.InstancedMesh[]>()
  /** The object behind each instance of a mesh. */
  readonly #ids = new Map<THREE.Object3D, number[]>()
  readonly #models: Record<ObjectType, Model>
  readonly #clocks = new Map<ObjectType, ClockScreens>()

  constructor(models: Record<ObjectType, Model>) {
    this.#models = models
    for (const [type, { clock }] of Object.entries(models) as [ObjectType, Model][])
      if (clock) this.#clocks.set(type, new ClockScreens(clock))
  }

  update(island: Island) {
    const byType = new Map<ObjectType, PlacedObject[]>()
    for (const object of island.objects) {
      if (object.id === this.hiddenId) continue
      const sameType = byType.get(object.type)
      if (sameType) sameType.push(object)
      else byType.set(object.type, [object])
    }

    for (const [type, meshes] of this.#meshes) if (!byType.has(type)) for (const mesh of meshes) mesh.count = 0

    const stand = new THREE.Object3D()
    for (const [type, objects] of byType) {
      const meshes = this.#meshesWithRoom(type, objects.length)
      objects.forEach((object, i) => {
        standAt(type, object, stand)
        stand.updateMatrix()
        for (const mesh of meshes) mesh.setMatrixAt(i, stand.matrix)
      })
      const ids = objects.map(({ id }) => id)
      for (const mesh of meshes) {
        mesh.count = objects.length
        mesh.instanceMatrix.needsUpdate = true
        mesh.computeBoundingSphere()
        this.#ids.set(mesh, ids)
      }
    }
  }

  /** The nearest object along a line of sight. */
  hit(raycaster: THREE.Raycaster): number | undefined {
    this.group.updateMatrixWorld() // objects placed since the view was last drawn are hit too
    const [nearest] = raycaster.intersectObjects(this.group.children, false)
    return nearest && this.#ids.get(nearest.object)?.[nearest.instanceId!]
  }

  #meshesWithRoom(type: ObjectType, count: number): THREE.InstancedMesh[] {
    const existing = this.#meshes.get(type)
    if (existing && existing[0]!.instanceMatrix.count >= count) return existing
    for (const mesh of existing ?? []) {
      this.group.remove(mesh)
      this.#ids.delete(mesh)
      mesh.dispose()
    }
    const { geometry, materials } = this.#models[type]
    // An instanced mesh can't grow, so make room for twice as many as needed now.
    const room = Math.max(8, count * 2)
    const mesh = new THREE.InstancedMesh(geometry, materials, room)
    mesh.castShadow = true
    mesh.receiveShadow = true
    const meshes: THREE.InstancedMesh[] = [mesh]
    const clocks = this.#clocks.get(type)
    if (clocks) meshes.push(clocks.mesh(room))
    this.#meshes.set(type, meshes)
    this.group.add(...meshes)
    return meshes
  }
}
