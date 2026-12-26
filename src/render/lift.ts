import * as THREE from "three"
import { type Along, BELT_SPEED, CABLE_SPEED, CHAIRS, type Lift } from "../sim/lift"
import type { Bits } from "./held"
import type { Place } from "./penguins"
import type { PropLayer } from "./props"

// What always moves at Sled Mountain. It is drawn along with what penguins have with them, so it costs hardly any draw calls.

/** Seen from the penguin in it. */
const CHAIR = { ahead: -0.04, up: 0 }
/** As large as those that penguins ride, but smaller while it is still in a heap. */
const TUBE = { ahead: 0, up: 0, size: 1.4 }
const [IN_HEAP, OUT_OF_IT] = [0.5, 0.4]
/** The belt's bars and the wheels' spokes, in tiles: how wide, high and long. */
const BAR = { color: 0x8b929e, wide: 0.46, high: 0.03, long: 0.045 }
const SPOKE = { color: 0x6d717c, wide: 0.08, high: 0.06, up: 0.004, count: 6 }
/** How near the ends of the belt its bars go down into it. */
const SINKS = 0.12

/** Filled in again for each thing rather than made anew. */
const at: Along & Place & { tilt: THREE.Quaternion } = {
  x: 0,
  y: 0,
  z: 0,
  heading: 0,
  steep: 0,
  tilt: new THREE.Quaternion(),
}
const side = new THREE.Vector3()
const lean = () => at.tilt.setFromAxisAngle(side.set(Math.cos(at.heading), 0, -Math.sin(at.heading)), -at.steep)

/** Adds the chairs, tubes, bars and spokes of a lift as they are at a time. */
export function addLift(bits: Bits, tubes: PropLayer, chairs: PropLayer, lift: Lift, clock: number) {
  const [gone, up] = [clock * CABLE_SPEED, clock * BELT_SPEED]
  at.tilt.identity()
  for (let k = 0; k < CHAIRS; k++) chairs.add(lift.chairs.locate((gone % lift.chairGap) + k * lift.chairGap, at), CHAIR)
  for (const { x, y, z, reach } of lift.wheels) {
    at.x = x
    at.y = y
    at.z = z
    for (let k = 0; k < SPOKE.count; k++) {
      at.heading = gone / reach + (k * Math.PI * 2) / SPOKE.count
      bits.from(at).add("box", SPOKE.color, 0, SPOKE.up, reach / 2, SPOKE.wide, SPOKE.high, reach - 0.1)
    }
  }
  for (let along = up % lift.tubeGap; along < lift.tubes.length; along += lift.tubeGap) {
    lift.tubes.locate(along, at)
    lean()
    const fromHeap = Math.min(along, lift.tubes.length - along)
    TUBE.size = 1.4 * Math.min(1, IN_HEAP + ((1 - IN_HEAP) * fromHeap) / OUT_OF_IT)
    tubes.add(at, TUBE)
  }
  // Halfway between two tubes.
  const first = up - lift.beltStart + lift.barGap / 2
  const { barGap, belt } = lift
  for (let along = ((first % barGap) + barGap) % barGap; along < belt.length; along += barGap) {
    belt.locate(along, at)
    lean()
    const sunk = Math.max(0, 1 - Math.min(along, belt.length - along) / SINKS)
    bits.from(at).add("box", BAR.color, 0, -0.01 - sunk * 0.05, 0, BAR.wide, BAR.high, BAR.long)
  }
}
