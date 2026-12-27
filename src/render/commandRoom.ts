import type { Cast } from "../sim/cast"
import type { Shaft } from "../sim/shaft"
import type { Bits } from "./held"
import { ENLARGED, openFor } from "./roomParts"

// The lift of the Command Room, as in blender/rooms/commandRoom.py: its door, and the disc that carries penguins.

/** The middle of its floor, how far from there the door goes round, how high that is, and how wide its opening is, in radians. */
const LIFT = { x: 2.46, y: 0.44, z: -1.5, reach: 0.385, high: 0.69, opening: 1.28 }
/** From how near somebody has the door wide open, and from how far off it starts to open, in tiles. */
const OPENED = { near: 0.72, far: 1.05 }
/** How far the disc sinks until the door is shut, so that it never opens into a hole. */
const SHUTS = 0.4
/** Of how many panes each half of the door is, which slide round behind the glass beside it. */
const PANES = 3
const [DISC, RIM, EDGE, GLASS] = [0x7f9f9c, 0x4a6a68, 0xcfe6ec, 0x7ff0b4]

export function commandLift(bits: Bits, all: Cast["all"], shaft?: Shaft) {
  const { x, y, z, reach, high, opening } = LIFT
  const middle = { x: x * ENLARGED, y: y * ENLARGED, z: z * ENLARGED, heading: 0 }
  const disc = (shaft?.disc ?? middle.y) - middle.y
  bits.from(middle)
  bits.add("disc", RIM, 0, disc - 0.026, 0, 0.7 * ENLARGED, 0.7 * ENLARGED, 0.048, Math.PI / 2)
  bits.add("disc", DISC, 0, disc - 0.014, 0, 0.62 * ENLARGED, 0.62 * ENLARGED, 0.031, Math.PI / 2)
  const wide = opening / 2 / PANES
  const slid = openFor(all, LIFT, OPENED) * Math.max(0, 1 + disc / SHUTS) * opening * 0.48
  const tall = high * ENLARGED
  for (const side of [-1, 1]) {
    for (let k = 0; k <= PANES; k++) {
      const isEdge = k === PANES // where the halves meet
      const turn = side * (slid + (isEdge ? 0.02 : (k + 0.5) * wide))
      const far = reach * ENLARGED
      const [form, color, w] = isEdge ? (["box", EDGE, 0.028] as const) : (["glass", GLASS, wide * far] as const)
      bits.add(form, color, Math.sin(turn) * far, tall / 2 + 0.01, Math.cos(turn) * far, w, tall, 0.018, 0, turn)
    }
  }
}
