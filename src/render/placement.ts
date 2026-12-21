import * as THREE from "three"
import { catalogEntry, type ObjectType } from "../sim/catalog"
import { footprint, GRID_SIZE, isLand, type Rotation, type Spot, type Point } from "../sim/grid"
import type { Model } from "./assets"
import { centerOf, facing } from "./objects"

const ALLOWED = 0x3ecf5b
const BLOCKED = 0xe8483f
/** Markers also have to show on top of path tiles. */
const MARKER_HEIGHT = 0.09
/** Just above the water. Everything on land stands at 0. */
export const AFLOAT_HEIGHT = -1.6
const SELECTION_BORDER = 0.15

const isAfloat = (type: ObjectType) => catalogEntry(type).at === "sea"

/** Works out what the pointer is over. */
export class Picker {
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

  /** The line of sight through a point on the screen. Only valid until the next call. */
  ray(clientX: number, clientY: number): THREE.Raycaster {
    const box = this.#canvas.getBoundingClientRect()
    this.#pointer.set(((clientX - box.left) / box.width) * 2 - 1, 1 - ((clientY - box.top) / box.height) * 2)
    this.#camera.updateMatrixWorld() // the view may not have been drawn since the camera last moved
    this.#raycaster.setFromCamera(this.#pointer, this.#camera)
    return this.#raycaster
  }

  /**
   * The point on the snow, in tiles, or undefined when pointing at the sky.
   * With something in hand that floats, it is the point on the water instead.
   */
  ground(clientX: number, clientY: number, holding?: ObjectType): Point | undefined {
    this.#ground.constant = holding && isAfloat(holding) ? -AFLOAT_HEIGHT : 0
    if (!this.ray(clientX, clientY).ray.intersectPlane(this.#ground, this.#hit)) return undefined
    return { x: this.#hit.x + GRID_SIZE / 2, z: this.#hit.z + GRID_SIZE / 2 }
  }
}

/** The first tile of a row of `size` tiles, centered on `value` as closely as possible and kept on the map. */
function snap(value: number, size: number): number {
  return THREE.MathUtils.clamp(Math.round(value - size / 2), 0, GRID_SIZE - size)
}

/** Centers a footprint on a point, snapped to tiles and kept on the map. */
export function snapToGrid(type: ObjectType, rotation: Rotation, point: Point): Spot {
  const { width, depth } = footprint(type, rotation)
  return { x: snap(point.x, width), z: snap(point.z, depth), rotation }
}

/** The outline of every tile on land. */
function landLines(): THREE.BufferGeometry {
  const points: number[] = []
  const line = (x1: number, z1: number, x2: number, z2: number) => {
    const middle = GRID_SIZE / 2
    points.push(x1 - middle, 0, z1 - middle, x2 - middle, 0, z2 - middle)
  }
  for (let z = 0; z <= GRID_SIZE; z++) {
    for (let x = 0; x <= GRID_SIZE; x++) {
      if (isLand(x, z) || isLand(x - 1, z)) line(x, z, x, z + 1)
      if (isLand(x, z) || isLand(x, z - 1)) line(x, z, x + 1, z)
    }
  }
  return new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(points, 3))
}

/** Shows where something would go (green or red), the tile lines, and what is selected. */
export class PlacementGuide {
  readonly group = new THREE.Group()
  readonly #models: Record<ObjectType, Model>
  readonly #ghost: THREE.Mesh<THREE.BufferGeometry, THREE.MeshLambertMaterial>
  readonly #pad = new THREE.Mesh(
    new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.45, depthWrite: false }),
  )
  readonly #lines = new THREE.LineSegments(landLines(), new THREE.LineBasicMaterial({ color: 0x9cc4dd }))
  readonly #selection = new THREE.Mesh(
    new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ color: 0xff9a1f }),
  )

  constructor(models: Record<ObjectType, Model>) {
    this.#models = models
    this.#ghost = new THREE.Mesh(
      models.path.geometry,
      new THREE.MeshLambertMaterial({ transparent: true, opacity: 0.6, depthWrite: false }),
    )
    this.#lines.position.y = MARKER_HEIGHT - 0.01
    this.#lines.visible = false
    this.group.add(this.#ghost, this.#pad, this.#lines, this.#selection)
    this.hideGhost()
    this.select(undefined)
  }

  showGhost(type: ObjectType, spot: Spot, allowed: boolean) {
    const color = allowed ? ALLOWED : BLOCKED
    this.#ghost.geometry = this.#models[type].geometry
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

  /** Shows the tiles on land while something that goes there is in hand. */
  showGrid(holding: ObjectType | undefined) {
    this.#lines.visible = holding !== undefined && !isAfloat(holding)
  }

  select(object: ({ type: ObjectType } & Spot) | undefined) {
    this.#selection.visible = object !== undefined
    if (!object) return
    this.#frame(this.#selection, object.type, object)
    this.#selection.scale.addScalar(SELECTION_BORDER * 2)
  }

  #frame(marker: THREE.Object3D, type: ObjectType, spot: Spot) {
    const { width, depth } = footprint(type, spot.rotation)
    centerOf(type, spot, marker.position).y = isAfloat(type) ? AFLOAT_HEIGHT : MARKER_HEIGHT
    marker.scale.set(width, 1, depth)
  }
}
