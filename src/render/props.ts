import * as THREE from "three"
import type { Model } from "./assets"
import type { Place } from "./penguins"
import { type Offset, snowballAt } from "./poses"

export const SLICES = 6
const matrix = new THREE.Matrix4()
const position = new THREE.Vector3()
const rotation = new THREE.Quaternion()
const scale = new THREE.Vector3()
const offset = new THREE.Vector3()
const angles = new THREE.Euler(0, 0, 0, "YXZ")

/** A copy of one thing for every penguin that uses it. Call `clear`, then `add` for each, then `show`. */
export class PropLayer {
  readonly mesh: THREE.InstancedMesh

  constructor({ geometry, materials }: Model, most: number) {
    // Three.js draws nothing of a shape that isn't divided into parts when it gets a list, even a list of one.
    const [first] = materials
    this.mesh = new THREE.InstancedMesh(geometry, geometry.groups.length > 0 ? materials : first, most)
    this.mesh.castShadow = true
    this.mesh.frustumCulled = false
    this.mesh.count = 0
  }

  clear() {
    this.mesh.count = 0
  }

  /** Adds one for a penguin. */
  add({ x, y, z, heading, tilt }: Place, { ahead, up, side = 0, turn = 0, tip = 0, size = 1 }: Offset) {
    const sin = Math.sin(heading)
    const cos = Math.cos(heading)
    offset.set(sin * ahead + cos * side, up, cos * ahead - sin * side)
    rotation.setFromEuler(angles.set(0, heading + turn, tip))
    if (tilt) {
      offset.applyQuaternion(tilt)
      rotation.premultiply(tilt)
    }
    matrix.compose(position.set(x, y, z).add(offset), rotation, scale.setScalar(size))
    this.mesh.setMatrixAt(this.mesh.count++, matrix)
  }

  show() {
    if (this.mesh.count > 0) this.mesh.instanceMatrix.needsUpdate = true // with none to draw, there is nothing to send
  }
}

export function createSnowballs(most: number): PropLayer {
  const material = new THREE.MeshLambertMaterial({ color: 0xf4f9ff })
  return new PropLayer({ geometry: new THREE.SphereGeometry(0.05, 10, 8), materials: [material] }, most)
}

/** The colors of pets, like those on the posts at the Pet Park. */
const PET_COLORS = [0x3f8fe0, 0xe8485a, 0x3fae4a, 0xf2c62f, 0x8a5ae0, 0xf08a35, 0xee78b8, 0x33343c, 0xf2f4f8].map(
  (color) => new THREE.Color(color),
)

/** Pets, each with fur of its own color. The fur is a part of the model without colors, and the face the rest of it. */
export class PetLayer {
  readonly #parts: PropLayer[]

  constructor({ geometry, materials }: Model, most: number) {
    this.#parts = geometry.groups.map(({ start, count, materialIndex }) => {
      const part = new THREE.BufferGeometry().setIndex(geometry.index)
      for (const [name, attribute] of Object.entries(geometry.attributes)) part.setAttribute(name, attribute)
      part.setDrawRange(start, count)
      return new PropLayer({ geometry: part, materials: [materials[materialIndex!]!] }, most)
    })
    for (const { mesh } of this.#parts) if (hasFur(mesh)) mesh.setColorAt(0, PET_COLORS[0]!) // makes room for the colors
  }

  get meshes(): THREE.InstancedMesh[] {
    return this.#parts.map(({ mesh }) => mesh)
  }

  clear() {
    for (const part of this.#parts) part.clear()
  }

  /** `color` is the number of one of the colors. */
  add(place: Place, at: Offset, color: number) {
    for (const part of this.#parts) {
      if (part.mesh.instanceColor) part.mesh.setColorAt(part.mesh.count, PET_COLORS[color % PET_COLORS.length]!)
      part.add(place, at)
    }
  }

  show() {
    for (const { mesh } of this.#parts) if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true
    for (const part of this.#parts) part.show()
  }
}

const hasFur = ({ material }: THREE.InstancedMesh) => !(material as THREE.Material).vertexColors

/** Adds the ball of a penguin that has been throwing for `time` seconds at something `distance` away. */
export function addSnowball(balls: PropLayer, thrower: Place, time: number, distance: number) {
  const ball = snowballAt(time, distance)
  if (ball) balls.add(thrower, ball)
}

/** Adds a pizza, from `eaten` 0 for a whole one to 1 for none left. */
export function addPizza(slices: PropLayer, eater: Place, { ahead, up }: Offset, eaten: number) {
  for (let i = Math.floor(eaten * SLICES); i < SLICES; i++)
    slices.add(eater, { ahead, up, turn: (i * Math.PI * 2) / SLICES })
}
