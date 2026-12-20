import * as THREE from "three"
import type { Part } from "./assets"

const COLORS = [0x2f55c8, 0xd23b36, 0x2f9a48, 0xf08a28, 0x7d45b5, 0xe870ad, 0x2aa6b8, 0x3b3f4a, 0xe9c22f, 0x8a5a34]
/** How quickly a penguin turns to face a new way, per second. */
const TURN_SPEED = 9

const matrix = new THREE.Matrix4()
const position = new THREE.Vector3()
const rotation = new THREE.Quaternion()
const angles = new THREE.Euler(0, 0, 0, "YXZ")
const scale = new THREE.Vector3(1, 1, 1)

/** Draws a crowd of penguins in a couple of draw calls. Each keeps its color as long as it keeps its number. */
export class PenguinLayer {
  readonly group = new THREE.Group()
  readonly #meshes: THREE.InstancedMesh[]
  /** Which way each one faces right now. */
  readonly #facing: Float32Array

  constructor(parts: readonly Part[], most: number) {
    this.#facing = Float32Array.from({ length: most }, () => Math.random() * Math.PI * 2)
    this.#meshes = parts.map(({ geometry, material }) => {
      const mesh = new THREE.InstancedMesh(geometry, material, most)
      if (!material.vertexColors) {
        // The feathers. The model leaves them uncolored, so each penguin gets its own color.
        const color = new THREE.Color()
        for (let i = 0; i < most; i++) mesh.setColorAt(i, color.setHex(COLORS[i % COLORS.length]!))
      }
      mesh.castShadow = true
      mesh.frustumCulled = false // they roam, so a fixed outline would be wrong
      mesh.count = 0
      return mesh
    })
    this.group.add(...this.#meshes)
  }

  /** Turns one penguin a little further toward a direction. */
  turn(i: number, heading: number, seconds: number) {
    const gap = heading - this.#facing[i]!
    this.#facing[i]! += Math.atan2(Math.sin(gap), Math.cos(gap)) * Math.min(1, TURN_SPEED * seconds)
  }

  /** Puts one penguin somewhere. `waddle` runs from -1 to 1 as it rocks from foot to foot. */
  place(i: number, x: number, y: number, z: number, waddle: number) {
    position.set(x, y + Math.abs(waddle) * 0.03, z)
    angles.set(0, this.#facing[i]!, waddle * 0.1)
    matrix.compose(position, rotation.setFromEuler(angles), scale)
    for (const mesh of this.#meshes) mesh.setMatrixAt(i, matrix)
  }

  /** Call after placing them: draws the first `count`. */
  show(count: number) {
    for (const mesh of this.#meshes) {
      mesh.count = count
      mesh.instanceMatrix.needsUpdate = true
    }
  }
}
