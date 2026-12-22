import * as THREE from "three"
import { SEA_LEVEL } from "../sim/coast"
import type { Trace } from "../sim/plan"
import { type Pose, RALLY } from "../sim/pose"
import type { Place } from "./penguins"
import { digging, type Offset, pulling } from "./poses"

/** What little things are put together from, each one unit big. A stick stands on its end; the others are round their middle. */
const FORMS = {
  ball: () => new THREE.SphereGeometry(0.5, 9, 6),
  stick: () => new THREE.CylinderGeometry(0.5, 0.5, 1, 8).translate(0, 0.5, 0),
  box: () => new THREE.BoxGeometry(1, 1, 1),
}
type Form = keyof typeof FORMS

const matrix = new THREE.Matrix4()
const position = new THREE.Vector3()
const rotation = new THREE.Quaternion()
const scale = new THREE.Vector3()
const angles = new THREE.Euler(0, 0, 0, "YXZ")
const tint = new THREE.Color()

/**
 * Balls, sticks and boxes of any size and color, for everything small that penguins hold, throw or leave behind. Each
 * form is drawn at once, however many things are made of it.
 */
export class Bits {
  readonly #meshes: Record<Form, THREE.InstancedMesh>
  readonly #most: number
  #place: Place = { x: 0, y: 0, z: 0, heading: 0 }

  constructor(most: number) {
    this.#most = most
    const mesh = (form: Form) => {
      const made = new THREE.InstancedMesh(FORMS[form](), new THREE.MeshLambertMaterial(), most)
      made.setColorAt(0, tint) // makes room for the colors
      made.castShadow = true
      made.frustumCulled = false
      made.count = 0
      return made
    }
    this.#meshes = { ball: mesh("ball"), stick: mesh("stick"), box: mesh("box") }
  }

  get meshes(): THREE.InstancedMesh[] {
    return Object.values(this.#meshes)
  }

  clear() {
    for (const form of ["ball", "stick", "box"] as const) this.#meshes[form].count = 0
  }

  /** What is added from now on is placed as seen from here. */
  from(place: Place): this {
    this.#place = place
    return this
  }

  /**
   * Adds one: how far to the left, up and ahead it is; how wide, tall and long; and how far it is tipped forward, then
   * turned, then tipped to its right. It takes numbers rather than lists, which would be made anew in every frame.
   */
  add(
    form: Form,
    color: number,
    side: number,
    up: number,
    ahead: number,
    wide: number,
    tall = wide,
    long = wide,
    forward = 0,
    turn = 0,
    right = 0,
  ) {
    const mesh = this.#meshes[form]
    if (mesh.count === this.#most) return
    const { x, y, z, heading, tilt } = this.#place
    const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
    position.set(sin * ahead + cos * side, up, cos * ahead - sin * side)
    rotation.setFromEuler(angles.set(forward, heading + turn, right))
    if (tilt) {
      position.applyQuaternion(tilt)
      rotation.premultiply(tilt)
    }
    position.x += x
    position.y += y
    position.z += z
    mesh.setMatrixAt(mesh.count, matrix.compose(position, rotation, scale.set(wide, tall, long)))
    mesh.setColorAt(mesh.count++, tint.setHex(color))
  }

  show() {
    for (const form of ["ball", "stick", "box"] as const) {
      const mesh = this.#meshes[form]
      if (mesh.count === 0) continue // with none to draw, there is nothing to send
      mesh.instanceMatrix.needsUpdate = mesh.instanceColor!.needsUpdate = true
    }
  }
}

const [SNOW, SHADE, FOAM, DROP] = [0xf8fbff, 0xc6d3ea, 0xffffff, 0xbfe8f7]
const [WOOD, STEEL, RED, PAPER, IRON, HOLE] = [0x8a5a34, 0x9fb0c0, 0xd8322e, 0xfdfbf2, 0x6f6f62, 0x2b2b2f]
const FISH = 0xf08a35

/** Little things flying up from a point and falling back, over and over, `each` seconds apart from one another. */
function spray(
  bits: Bits,
  time: number,
  color: number,
  side: number,
  up: number,
  ahead: number,
  size: number,
  high: number,
) {
  for (let k = 0; k < 4; k++) {
    const t = (time * 1.6 + k / 4) % 1
    const angle = k * 2.4 + 0.6
    const out = 0.05 + t * 0.2
    bits.add(
      "ball",
      color,
      side + Math.cos(angle) * out,
      up + high * 4 * t * (1 - t),
      ahead + Math.sin(angle) * out,
      size,
    )
  }
}

/** What a penguin has in its flippers, or stirs up, in each of the poses that go with something. */
const HELD: Partial<Record<Pose, (bits: Bits, time: number, place: Place, color: number | undefined) => void>> = {
  fish(bits, time, { y }) {
    const pull = pulling(time)
    const [lean, long] = [1.05 - pull * 0.75, 0.95]
    bits.add("stick", WOOD, 0, 0.2, 0.15, 0.028, long, 0.028, lean)
    const [tipUp, tipAhead] = [0.2 + long * Math.cos(lean), 0.15 + long * Math.sin(lean)]
    // The line hangs from the rod's tip to the float, or to the fish on its way up.
    const water = SEA_LEVEL - y + 0.03 + Math.sin(time * 2.5) * 0.012
    const end = water + (tipUp - 0.42 - water) * pull
    bits.add("stick", PAPER, 0, end, tipAhead, 0.012, tipUp - end, 0.012)
    if (pull === 0) return bits.add("ball", RED, 0, water, tipAhead, 0.09)
    const flap = Math.sin(time * 22) * 0.5
    bits.add("ball", FISH, 0, end - 0.09, tipAhead, 0.06, 0.2, 0.11, 0, flap)
    bits.add("box", FISH, 0, end - 0.21, tipAhead, 0.02, 0.07, 0.13, 0, flap)
  },
  swim(bits, time, { y }) {
    if (y > SEA_LEVEL + 0.03) return // leaping
    // Its wake.
    const wave = Math.sin(time * 5) * 0.03
    for (const side of [-1, 1])
      bits.add("ball", FOAM, side * (0.17 + wave), 0.005, 0.12 - wave, 0.1, 0.03, 0.3, 0, side * -0.35)
    bits.add("ball", FOAM, 0, 0.005, -0.1, 0.16, 0.05, 0.16)
  },
  shiver(bits, time) {
    spray(bits, time, DROP, 0, 0.3, 0, 0.045, 0.25)
    spray(bits, time + 0.4, DROP, 0, 0.15, 0, 0.035, 0.2)
  },
  toast(bits, time) {
    bits.add("stick", WOOD, 0.1, 0.18, 0.12, 0.022, 0.36, 0.022, 1.35)
    bits.add("ball", time % 12 < 8 ? PAPER : 0xd9a05a, 0.1, 0.27, 0.5, 0.075, 0.075, 0.1)
  },
  read(bits, time, _, color = 0x3a70b5) {
    for (const side of [-1, 1]) {
      bits.add("box", color, side * 0.075, 0.2, 0.25, 0.15, 0.012, 0.2, 0.75, 0, side * -0.25)
      bits.add("box", PAPER, side * 0.072, 0.212, 0.242, 0.135, 0.012, 0.18, 0.75, 0, side * -0.25)
    }
    const turning = Math.min(1, (time % 6) / 0.7)
    if (turning < 1)
      bits.add(
        "box",
        PAPER,
        Math.cos(turning * Math.PI) * 0.06,
        0.25,
        0.23,
        0.13,
        0.006,
        0.17,
        0.75,
        0,
        turning * Math.PI,
      )
  },
  dig(bits, time, _, color = SHADE) {
    const load = digging(time)
    const lean = 2.15 - load * 0.75
    const [up, ahead] = [0.36 + load * 0.08, 0.12]
    bits.add("stick", WOOD, 0.03, up, ahead, 0.032, 0.36, 0.032, lean)
    const [endUp, endAhead] = [up + 0.42 * Math.cos(lean), ahead + 0.42 * Math.sin(lean)]
    bits.add("box", STEEL, 0.03, endUp, endAhead, 0.15, 0.17, 0.02, lean)
    if (load > 0.1) bits.add("ball", color, 0.03, endUp + 0.03, endAhead, 0.13, 0.08, 0.13)
    // The heap beside the hole grows as it digs.
    const heap = Math.min(1, 0.3 + time / 12)
    bits.add("ball", color, 0.36, 0, 0.3, 0.3 * heap, 0.2 * heap, 0.3 * heap)
    bits.add("ball", 0x55463e, 0.02, 0, 0.42, 0.24, 0.012, 0.2)
  },
  wash(bits, time) {
    spray(bits, time, FOAM, 0, 0.27, 0.47, 0.07, 0.28)
    spray(bits, time * 0.7 + 0.3, DROP, 0, 0.26, 0.47, 0.04, 0.4)
  },
  snack(bits, _, __, color = 0xdba05a) {
    bits.add("box", RED, 0.07, 0.24, 0.2, 0.1, 0.1, 0.1)
    bits.add("ball", color, 0.07, 0.31, 0.2, 0.13, 0.11, 0.13)
  },
  guide(bits, time) {
    const wave = Math.sin(time * 6) * 0.12
    bits.add("stick", WOOD, 0.22, 0.3, 0, 0.022, 0.42, 0.022)
    bits.add("box", RED, 0.32, 0.64, 0, 0.2, 0.13, 0.012, 0, wave)
  },
  peek(bits, _, { y }) {
    if (y > -0.02) return
    // The hole, just over the cover that lies there, and the cover on its head.
    bits.add("stick", HOLE, 0, 0.022 - y, 0, 0.5, 0.004, 0.5)
    bits.add("stick", IRON, 0, 0.455, 0, 0.5, 0.03, 0.5, 0.08)
    bits.add("stick", 0x8d8d7e, 0, 0.484, 0, 0.4, 0.006, 0.4, 0.08)
  },
}

/** Adds what goes with a pose, for a penguin that has held it for `time` seconds. */
export function addHeld(bits: Bits, pose: Pose, time: number, place: Place, color?: number) {
  HELD[pose]?.(bits.from(place), time, place, color)
}

/** Adds the snowball that a penguin pushes along, or lifts, given how far across it is. */
export function addRolled(bits: Bits, pose: Pose, time: number, place: Place, across: number) {
  const up = pose === "lift" ? Math.min(1, time) * 0.42 : 0
  bits.from(place).add("ball", SNOW, 0, across / 2 + up, 0.13 + across / 2, across)
}

const LEFT = { angel: [SHADE, 0x9fb0d0], ground: 0.012 } as const

/** How high the balls of a snowman are, and how far across, from the bottom up. */
const SNOWMAN = [
  { up: 0.21, across: 0.46 },
  { up: 0.53, across: 0.33 },
  { up: 0.77, across: 0.24 },
] as const

/** Adds what is left of something done: an angel in the snow, or a snowman as far as it is made. `whole` is 1 until it melts. */
export function addTrace(bits: Bits, { kind, place, stage }: Trace, whole: number) {
  bits.from(place)
  if (kind === "angel") {
    const [shade, dark] = LEFT.angel
    bits.add("ball", dark, 0, 0, -0.24, 0.3 * whole, LEFT.ground, 0.44 * whole)
    for (const side of [-1, 1]) {
      bits.add("ball", shade, side * 0.25, 0, -0.27, 0.34 * whole, LEFT.ground * 0.8, 0.4 * whole, 0, side * 0.3)
      bits.add("ball", shade, side * 0.09, 0, 0.03, 0.12 * whole, LEFT.ground, 0.16 * whole)
    }
    return
  }
  for (const { up, across } of SNOWMAN.slice(0, stage)) bits.add("ball", SNOW, 0, up * whole, 0, across, across * whole)
  if (stage < 4) return
  const head = 0.79 * whole
  bits.add("stick", FISH, 0, head - 0.01, 0.1, 0.045, 0.13, 0.045, Math.PI / 2)
  for (const side of [-1, 1]) {
    bits.add("ball", HOLE, side * 0.05, head + 0.04, 0.105, 0.035)
    bits.add("stick", WOOD, side * 0.14, 0.56 * whole, 0, 0.026, 0.3, 0.026, 0, 0, side * -1.1)
  }
  bits.add("stick", RED, 0, 0.64 * whole, 0, 0.25, 0.05 * whole, 0.25)
  for (const up of [0.5, 0.58]) bits.add("ball", HOLE, 0, up * whole, 0.16, 0.035)
}

/** Seconds a ball takes from one penguin to the other. */
const HALF = RALLY / 2

/**
 * Adds a volleyball, if it is this penguin's: the one it hit last, on its way to the other one or, if nobody was there
 * then, straight up and down again. It hits one each time `time` comes to another RALLY, and has been there for `there`
 * seconds. `other` is how far away the other one stands, if it is there, and for how long it has been.
 */
export function addVolleyball(
  bits: Bits,
  place: Place,
  there: number,
  time: number,
  other?: { distance: number; there: number },
) {
  const since = ((time % RALLY) + RALLY) % RALLY // the time can be before the first
  if (there < since) return // it came too late to hit it
  const hasOther = other !== undefined && other.there >= since
  // It only hit the ball if that came to it: always when alone, and else from the other one's last hit.
  if (other && other.there >= since + HALF && there < since + HALF) return
  if (hasOther && since > HALF) return // the other one's turn
  const way = since / (hasOther ? HALF : RALLY)
  const high = 0.52 + (hasOther ? 3.4 : 4.4) * way * (1 - way)
  bits.from(place).add("ball", FOAM, 0, high, 0.14 + (hasOther ? way * (other.distance - 0.28) : 0), 0.2)
}

export function addSnowball(bits: Bits, thrower: Place, ball: Offset | undefined) {
  if (ball) bits.from(thrower).add("ball", SNOW, ball.side ?? 0, ball.up, ball.ahead, 0.1 * (ball.size ?? 1))
}

export function addSurfboard(bits: Bits, place: Place) {
  bits.from(place).add("ball", 0xf2c43a, 0, 0.03, 0, 0.3, 0.06, 0.8)
}
