import * as THREE from "three"
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js"
import { catalogEntry, OBJECT_TYPES, type ObjectType } from "../sim/catalog"

function colored(geometry: THREE.BufferGeometry, color: THREE.Color): THREE.BufferGeometry {
  const { count } = geometry.getAttribute("position")
  const colors = new Float32Array(count * 3)
  for (let i = 0; i < count; i++) color.toArray(colors, i * 3)
  return geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3))
}

/** A plain block with a door, standing in until the real model exists. */
export function placeholderGeometry(type: ObjectType): THREE.BufferGeometry {
  const { width, depth } = catalogEntry(type)
  const hue = OBJECT_TYPES.indexOf(type) / OBJECT_TYPES.length
  const height = type === "path" ? 0.06 : Math.max(width, depth) * 0.7
  const inset = type === "path" ? 0 : 0.3
  const body = new THREE.BoxGeometry(width - inset, height, depth - inset).translate(0, height / 2, 0)
  const parts = [colored(body, new THREE.Color().setHSL(hue, 0.6, 0.6))]
  if (type !== "path") {
    const door = new THREE.BoxGeometry(0.3, height * 0.5, 0.1).translate(0, height * 0.25, (depth - inset) / 2)
    parts.push(colored(door, new THREE.Color(0x4a3020)))
  }
  return mergeGeometries(parts)
}
