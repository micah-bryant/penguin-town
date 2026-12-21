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
    this.mesh = new THREE.InstancedMesh(geometry, materials, most)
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

/** Boards to stand on: small for skating, and larger for surfing. */
export function createBoards(most: number): PropLayer {
  const material = new THREE.MeshLambertMaterial({ color: 0xf2c43a })
  const geometry = new THREE.SphereGeometry(1, 12, 6).scale(0.075, 0.015, 0.2).translate(0, 0.015, 0)
  return new PropLayer({ geometry, materials: [material] }, most)
}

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
