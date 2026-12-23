import * as THREE from "three"
import { vi } from "vitest"
import { bringToLife } from "../../src/life"
import type { Limb, Model } from "../../src/render/assets"
import type { View } from "../../src/render/scene"

// The living island as src/life.ts draws it, without a browser. A test that uses this has to replace the snowfall,
// which needs one: vi.mock("../../src/render/snowfall", ...).

/** An empty shape. */
export const model = (): Model => ({ geometry: new THREE.BufferGeometry(), materials: [new THREE.MeshBasicMaterial()] })

/** Where each of the things drawn stands. */
export const drawn = (mesh: THREE.InstancedMesh) =>
  Array.from({ length: mesh.count }, (_, i) => {
    const matrix = new THREE.Matrix4()
    mesh.getMatrixAt(i, matrix)
    return new THREE.Vector3().setFromMatrixPosition(matrix)
  })

/** Sees all of the island. */
export const EVERYTHING = new THREE.OrthographicCamera(-60, 60, 60, -60, -60, 60)

/**
 * Brings the island to life with penguins of one part, for a camera, and for a player who does or doesn't want less
 * motion. `advance` goes on by so many seconds. With `hasFar`, those far away are drawn as `farPenguins` instead, in a
 * picture so many `dots` high.
 */
export function startLife(camera: THREE.Camera = EVERYTHING, wantsLessMotion = false, hasFar = false, dots = 900) {
  vi.stubGlobal("matchMedia", () => ({ matches: wantsLessMotion }))
  const pet = new THREE.BoxGeometry() // whose sides are its parts
  const gear = {
    pet: { geometry: pet, materials: Array.from({ length: 6 }, () => new THREE.MeshBasicMaterial()) },
    petGrumpy: model(),
    petToothy: model(),
    tube: model(),
    liftChair: model(),
    skateboard: model(),
    speedboat: model(),
  }
  const { geometry, materials } = model()
  const body: Limb = { name: "penguin", joint: new THREE.Vector3(), geometry, material: materials[0]! }
  const scene = new THREE.Scene()
  const advance = bringToLife(
    { scene, camera, renderer: { domElement: { height: dots } } } as View,
    [body],
    gear,
    hasFar ? [body] : [],
  )
  const crowd = scene.children[0]!.children as THREE.InstancedMesh[]
  const gearMesh = (kind: Exclude<keyof typeof gear, "pet" | "petGrumpy" | "petToothy">) =>
    crowd.find((mesh) => mesh.geometry === gear[kind].geometry)!
  return {
    advance,
    penguins: crowd[0]!,
    farPenguins: crowd[1]!,
    gearMesh,
    pets: crowd.find((mesh) => mesh.geometry.index === pet.index)!,
    /** The balls, sticks and boxes that small things are made of. */
    bits: crowd.filter(({ geometry: { type } }) => /^(Sphere|Cylinder|Box)Geometry$/.test(type)),
  }
}
