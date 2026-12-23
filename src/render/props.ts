import * as THREE from "three"
import type { Model } from "./assets"
import { hasRoom, send } from "./instances"
import type { Place } from "./penguins"
import type { Offset } from "./poses"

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
    if (!hasRoom(this.mesh)) return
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
    send(this.mesh)
  }
}

/** The colors of pets, as in the original: blue, red, green, yellow, purple, orange, pink, black, white and brown. */
const FURS = [0x33ccff, 0xee4444, 0x33cc00, 0xffff00, 0xad5fc6, 0xfe9900, 0xffccff, 0x666666, 0xffffee, 0x72491d].map(
  (color) => new THREE.Color(color),
)
/** Those with a face of their own: the black ones are grumpy, and the orange ones have two big teeth. */
const FACES = { petGrumpy: 7, petToothy: 5 }

/** The pet, whose fur has no colors in the model, and the faces that some have instead of its own. */
export type PetModels = Record<"pet" | keyof typeof FACES, Model>

/** Pets, each with fur of its own color, and the face that goes with that. */
export class PetLayer {
  readonly #fur: PropLayer
  readonly #face: PropLayer
  readonly #faces = new Map<number, PropLayer>()

  constructor(models: PetModels, most: number) {
    const parts = partsOf(models.pet, most)
    this.#fur = parts.find(({ mesh }) => !(mesh.material as THREE.Material).vertexColors)!
    this.#face = parts.find((part) => part !== this.#fur)!
    this.#fur.mesh.setColorAt(0, FURS[0]!) // makes room for the colors
    for (const [name, color] of Object.entries(FACES) as [keyof typeof FACES, number][])
      this.#faces.set(color, new PropLayer(models[name], most))
    // A face lies close on the fur, whose shadow is enough for both.
    for (const { mesh } of [this.#face, ...this.#faces.values()]) mesh.castShadow = false
  }

  get #all(): PropLayer[] {
    return [this.#fur, this.#face, ...this.#faces.values()]
  }

  get meshes(): THREE.InstancedMesh[] {
    return this.#all.map(({ mesh }) => mesh)
  }

  clear() {
    for (const part of this.#all) part.clear()
  }

  /** `color` is the number of one of the colors. */
  add(place: Place, at: Offset, color: number) {
    const kind = color % FURS.length
    this.#fur.mesh.setColorAt(this.#fur.mesh.count, FURS[kind]!)
    this.#fur.add(place, at)
    ;(this.#faces.get(kind) ?? this.#face).add(place, at)
  }

  show() {
    for (const part of this.#all) part.show()
  }
}

/** A layer for each part of a model that has a material of its own. */
const partsOf = ({ geometry, materials }: Model, most: number) =>
  geometry.groups.map(({ start, count, materialIndex }) => {
    const part = new THREE.BufferGeometry().setIndex(geometry.index)
    for (const [name, attribute] of Object.entries(geometry.attributes)) part.setAttribute(name, attribute)
    part.setDrawRange(start, count)
    return new PropLayer({ geometry: part, materials: [materials[materialIndex!]!] }, most)
  })

/** Adds a pizza, from `eaten` 0 for a whole one to 1 for none left. */
export function addPizza(slices: PropLayer, eater: Place, { ahead, up }: Offset, eaten: number) {
  for (let i = Math.floor(eaten * SLICES); i < SLICES; i++)
    slices.add(eater, { ahead, up, turn: (i * Math.PI * 2) / SLICES })
}
