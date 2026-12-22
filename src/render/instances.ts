import type * as THREE from "three"

/** Sends the graphics chip where the copies that are drawn are, and their colors, but nothing of the room left for more. */
export function send({ count, instanceMatrix, instanceColor }: THREE.InstancedMesh) {
  if (count === 0) return
  for (const attribute of [instanceMatrix, instanceColor]) {
    if (!attribute) continue
    attribute.clearUpdateRanges()
    attribute.addUpdateRange(0, count * attribute.itemSize)
    attribute.needsUpdate = true
  }
}
