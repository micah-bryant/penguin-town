import * as THREE from "three"
import { type ObjectType } from "../sim/catalog"
import { footprint, GRID_SIZE, type Spot } from "../sim/grid"
import type { Island, PlacedObject } from "../sim/state"
import type { Model } from "./assets"

const UP = new THREE.Vector3(0, 1, 0)

/** World position of the middle of an object's footprint. */
export function centerOf(type: ObjectType, { x, z, rotation }: Spot, target: THREE.Vector3): THREE.Vector3 {
  const { width, depth } = footprint(type, rotation)
  return target.set(x + width / 2 - GRID_SIZE / 2, 0, z + depth / 2 - GRID_SIZE / 2)
}

export function facing(rotation: number, target: THREE.Quaternion): THREE.Quaternion {
  return target.setFromAxisAngle(UP, (rotation * Math.PI) / 2)
}

/** Draws every placed object, using one instanced mesh per type. */
export class ObjectLayer {
  readonly group = new THREE.Group()
  /** Left out of the drawing, for an object that is being moved. */
  hiddenId: number | undefined
  readonly #meshes = new Map<ObjectType, THREE.InstancedMesh>()
  /** The object behind each instance of a mesh. */
  readonly #ids = new Map<THREE.Object3D, number[]>()
  readonly #models: Record<ObjectType, Model>

  constructor(models: Record<ObjectType, Model>) {
    this.#models = models
  }

  update(island: Island) {
    const byType = new Map<ObjectType, PlacedObject[]>()
    for (const object of island.objects) {
      if (object.id === this.hiddenId) continue
      const sameType = byType.get(object.type)
      if (sameType) sameType.push(object)
      else byType.set(object.type, [object])
    }

    for (const [type, mesh] of this.#meshes) if (!byType.has(type)) mesh.count = 0

    const position = new THREE.Vector3()
    const rotation = new THREE.Quaternion()
    const scale = new THREE.Vector3(1, 1, 1)
    const matrix = new THREE.Matrix4()
    for (const [type, objects] of byType) {
      const mesh = this.#meshWithRoom(type, objects.length)
      objects.forEach((object, i) => {
        matrix.compose(centerOf(type, object, position), facing(object.rotation, rotation), scale)
        mesh.setMatrixAt(i, matrix)
      })
      mesh.count = objects.length
      mesh.instanceMatrix.needsUpdate = true
      mesh.computeBoundingSphere()
      this.#ids.set(
        mesh,
        objects.map(({ id }) => id),
      )
    }
  }

  /** The nearest object along a line of sight. */
  hit(raycaster: THREE.Raycaster): number | undefined {
    const [nearest] = raycaster.intersectObjects(this.group.children, false)
    return nearest && this.#ids.get(nearest.object)?.[nearest.instanceId!]
  }

  #meshWithRoom(type: ObjectType, count: number): THREE.InstancedMesh {
    const existing = this.#meshes.get(type)
    if (existing && existing.instanceMatrix.count >= count) return existing
    if (existing) {
      this.group.remove(existing)
      this.#ids.delete(existing)
      existing.dispose()
    }
    const { geometry, materials } = this.#models[type]
    // An instanced mesh can't grow, so make room for twice as many as needed now.
    const mesh = new THREE.InstancedMesh(geometry, materials, Math.max(8, count * 2))
    mesh.castShadow = true
    mesh.receiveShadow = true
    this.#meshes.set(type, mesh)
    this.group.add(mesh)
    return mesh
  }
}
