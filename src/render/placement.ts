import * as THREE from "three"
import type { ObjectType } from "../sim/catalog"
import { footprint, GRID_SIZE, type Rotation, type Spot } from "../sim/grid"
import { centerOf, facing } from "./objects"

const ALLOWED = 0x3ecf5b
const BLOCKED = 0xe8483f
const ABOVE_SNOW = 0.04
const SELECTION_BORDER = 0.15

/** The point on the snow under the pointer, in tiles, or undefined when pointing at the sky. */
export class GroundPicker {
  readonly #raycaster = new THREE.Raycaster()
  readonly #ground = new THREE.Plane(new THREE.Vector3(0, 1, 0))
  readonly #pointer = new THREE.Vector2()
  readonly #hit = new THREE.Vector3()
  readonly #camera: THREE.Camera
  readonly #canvas: HTMLCanvasElement

  constructor(camera: THREE.Camera, canvas: HTMLCanvasElement) {
    this.#camera = camera
    this.#canvas = canvas
  }

  pick(clientX: number, clientY: number): { x: number; z: number } | undefined {
    const box = this.#canvas.getBoundingClientRect()
    this.#pointer.set(((clientX - box.left) / box.width) * 2 - 1, 1 - ((clientY - box.top) / box.height) * 2)
    this.#raycaster.setFromCamera(this.#pointer, this.#camera)
    if (!this.#raycaster.ray.intersectPlane(this.#ground, this.#hit)) return undefined
    return { x: this.#hit.x + GRID_SIZE / 2, z: this.#hit.z + GRID_SIZE / 2 }
  }
}

/** Centers a footprint on a point, snapped to tiles and kept on the island. */
export function snapToGrid(type: ObjectType, rotation: Rotation, point: { x: number; z: number }): Spot {
  const { width, depth } = footprint(type, rotation)
  const snap = (value: number, size: number) =>
    THREE.MathUtils.clamp(Math.round(value - size / 2), 0, GRID_SIZE - size)
  return { x: snap(point.x, width), z: snap(point.z, depth), rotation }
}

/** Shows where something would go (green or red), the tile lines, and what is selected. */
export class PlacementGuide {
  readonly group = new THREE.Group()
  readonly #geometries: Record<ObjectType, THREE.BufferGeometry>
  readonly #ghost: THREE.Mesh<THREE.BufferGeometry, THREE.MeshLambertMaterial>
  readonly #pad = new THREE.Mesh(
    new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.45, depthWrite: false }),
  )
  readonly #lines = new THREE.GridHelper(GRID_SIZE, GRID_SIZE, 0x9cc4dd, 0x9cc4dd)
  readonly #selection = new THREE.Mesh(
    new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ color: 0xff9a1f }),
  )

  constructor(geometries: Record<ObjectType, THREE.BufferGeometry>) {
    this.#geometries = geometries
    this.#ghost = new THREE.Mesh(
      geometries.path,
      new THREE.MeshLambertMaterial({ transparent: true, opacity: 0.6, depthWrite: false }),
    )
    this.#lines.position.y = ABOVE_SNOW / 2
    this.#pad.position.y = ABOVE_SNOW
    this.#selection.position.y = ABOVE_SNOW
    this.#lines.visible = false
    this.group.add(this.#ghost, this.#pad, this.#lines, this.#selection)
    this.hideGhost()
    this.select(undefined)
  }

  showGhost(type: ObjectType, spot: Spot, allowed: boolean) {
    const color = allowed ? ALLOWED : BLOCKED
    this.#ghost.geometry = this.#geometries[type]
    this.#ghost.material.color.set(color)
    centerOf(type, spot, this.#ghost.position)
    facing(spot.rotation, this.#ghost.quaternion)
    this.#pad.material.color.set(color)
    this.#frame(this.#pad, type, spot)
    this.#ghost.visible = this.#pad.visible = true
  }

  hideGhost() {
    this.#ghost.visible = this.#pad.visible = false
  }

  showGrid(visible: boolean) {
    this.#lines.visible = visible
  }

  select(object: ({ type: ObjectType } & Spot) | undefined) {
    this.#selection.visible = object !== undefined
    if (!object) return
    this.#frame(this.#selection, object.type, object)
    this.#selection.scale.addScalar(SELECTION_BORDER * 2)
  }

  #frame(marker: THREE.Object3D, type: ObjectType, spot: Spot) {
    const { width, depth } = footprint(type, spot.rotation)
    const { y } = marker.position
    centerOf(type, spot, marker.position).y = y
    marker.scale.set(width, 1, depth)
  }
}
