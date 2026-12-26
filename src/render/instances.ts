import type * as THREE from "three"

const full = new WeakSet<THREE.InstancedMesh>()

/**
 * Whether one more copy fits. Drawing more than there is room for can black out the whole picture, so the extra ones have
 * to be left out, and the browser's console says it once.
 */
export function hasRoom(mesh: THREE.InstancedMesh): boolean {
  if (mesh.count < mesh.instanceMatrix.count) return true
  if (!full.has(mesh)) console.error(`Only ${mesh.instanceMatrix.count} of these can be drawn at a time`, mesh)
  full.add(mesh)
  return false
}

/**
 * Sends the graphics chip where the copies that are drawn are, their colors and `more` about each, but nothing of the room left for more.
 * With no copies the shape is hidden, as Three.js would get it ready to draw all the same.
 */
export function send(mesh: THREE.InstancedMesh, more?: THREE.InstancedBufferAttribute) {
  const { count, instanceMatrix, instanceColor } = mesh
  mesh.visible = count > 0
  if (count === 0) return
  for (const attribute of [instanceMatrix, instanceColor, more]) {
    if (!attribute) continue
    attribute.clearUpdateRanges()
    attribute.addUpdateRange(0, count * attribute.itemSize)
    attribute.needsUpdate = true
  }
}
