import * as THREE from "three"
import type { Cast } from "../sim/cast"
import { HORSE, tippedAt } from "../sim/rockingHorse"
import type { Pieces } from "./assets"
import { ENLARGED } from "./roomParts"

const ACROSS = new THREE.Vector3(Math.cos(HORSE.heading), 0, -Math.sin(HORSE.heading))

/** Rocks the horse of the Attic, a piece of its model, with whoever rides it. It rolls on its runners, so it doesn't slide. */
export function moveAttic(pieces: Pieces, all: Cast["all"]) {
  const horse = pieces["horse"]!
  const at = (horse.userData["at"] ??= horse.position.clone()) as THREE.Vector3
  const rest = all.find(({ rest: is }) => is?.pose === "rock")?.rest
  const tipped = rest ? tippedAt(rest.time, rest.seconds) : 0
  const far = HORSE.round * ENLARGED * tipped
  horse.quaternion.setFromAxisAngle(ACROSS, tipped)
  horse.position.set(at.x + Math.sin(HORSE.heading) * far, at.y, at.z + Math.cos(HORSE.heading) * far)
}
