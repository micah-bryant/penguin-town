import type { Pieces } from "./assets"
import { ENLARGED } from "./roomParts"

// The lift of blender/golden_lift.py, which more than one room has.

/** How far each half of its door slides, in the sizes of the scripts. */
const SLIDES = 0.37

/** Opens it so far, 0 to 1. `turn` is how it is turned in its script, in degrees. */
export function slideLift(pieces: Pieces, { turn }: { turn: number }, open: number) {
  const [x, z] = [Math.cos((turn * Math.PI) / 180), -Math.sin((turn * Math.PI) / 180)]
  for (const [name, way] of [
    ["liftLeft", -1],
    ["liftRight", 1],
  ] as const) {
    const { position, userData } = pieces[name]!
    const shut = (userData["shut"] ??= { x: position.x, z: position.z }) as { x: number; z: number }
    const slid = way * open * SLIDES * ENLARGED
    position.x = shut.x + x * slid
    position.z = shut.z + z * slid
  }
}
