import * as THREE from "three"
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js"
import { catalogEntry, type ThingType } from "../sim/catalog"
import type { Thing } from "../sim/layout"
import { heightAt, TOWN } from "../sim/town"
import type { Model } from "./assets"
import { ClockScreens } from "./clock"

const UP = new THREE.Vector3(0, 1, 0)

function placeOf({ type, x, z, turn, size, up }: Thing): THREE.Matrix4 {
  const turned = new THREE.Quaternion().setFromAxisAngle(UP, THREE.MathUtils.degToRad(turn))
  return new THREE.Matrix4().compose(
    new THREE.Vector3(x, up ?? (catalogEntry(type).inBank ? 0 : heightAt(x, z)), z),
    turned,
    new THREE.Vector3().setScalar(size),
  )
}

/** The part of a shape drawn with one material. The model lists that part's corners together, so only those are copied. */
function part(geometry: THREE.BufferGeometry, { start, count }: { start: number; count: number }) {
  const index = Array.from(geometry.index!.array.subarray(start, start + count))
  let [first, last] = [Infinity, 0]
  for (const corner of index) [first, last] = [Math.min(first, corner), Math.max(last, corner)]
  const piece = new THREE.BufferGeometry().setIndex(index.map((corner) => corner - first))
  for (const name of ["position", "normal", "color"]) {
    const { array, itemSize } = geometry.getAttribute(name) as THREE.BufferAttribute
    piece.setAttribute(name, new THREE.BufferAttribute(array.slice(first * itemSize, (last + 1) * itemSize), itemSize))
  }
  return piece
}

/**
 * Everything that stands on the island. None of it ever moves, so all of it that has the same material is one shape,
 * which draws far quicker than each thing by itself.
 */
export function createTown(models: Record<ThingType, Model>): THREE.Group {
  const group = new THREE.Group()
  const shapes = new Map<THREE.Material, THREE.BufferGeometry[]>()
  for (const thing of TOWN) {
    const { geometry, materials, clock } = models[thing.type]
    const place = placeOf(thing)
    for (const each of geometry.groups) {
      const material = materials[each.materialIndex!]!
      if (!shapes.has(material)) shapes.set(material, [])
      shapes.get(material)!.push(part(geometry, each).applyMatrix4(place))
    }
    if (clock) {
      const screen = new ClockScreens(clock).mesh()
      screen.applyMatrix4(place)
      group.add(screen)
    }
  }
  for (const [material, pieces] of shapes) {
    const mesh = new THREE.Mesh(mergeGeometries(pieces), material)
    mesh.castShadow = mesh.receiveShadow = true
    group.add(mesh)
  }
  return group
}

/** Finds the building at a point on the screen. */
export function createPicker(models: Record<ThingType, Model>, camera: THREE.Camera, canvas: HTMLCanvasElement) {
  // Copies that are never drawn: one for each building, and for each place, since those can stand in front of one.
  const solids = TOWN.filter(({ type }) => catalogEntry(type).kind !== "prop").map((thing) => {
    const { geometry, materials } = models[thing.type]
    const solid = new THREE.Mesh(geometry, materials)
    solid.matrixWorld.copy(placeOf(thing))
    return { type: thing.type, solid }
  })
  const raycaster = new THREE.Raycaster()
  const pointer = new THREE.Vector2()
  return (clientX: number, clientY: number): ThingType | undefined => {
    const box = canvas.getBoundingClientRect()
    pointer.set(((clientX - box.left) / box.width) * 2 - 1, 1 - ((clientY - box.top) / box.height) * 2)
    camera.updateMatrixWorld() // the view may not have been drawn since the camera last moved
    raycaster.setFromCamera(pointer, camera)
    const [nearest] = raycaster.intersectObjects(
      solids.map(({ solid }) => solid),
      false,
    )
    const type = solids.find(({ solid }) => solid === nearest?.object)?.type
    return type && catalogEntry(type).kind === "building" ? type : undefined
  }
}
