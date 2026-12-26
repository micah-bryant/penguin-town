import * as THREE from "three"
import type { Pose } from "../sim/pose"
import type { Walker } from "../sim/cast"
import type { Limb, LimbName } from "./assets"
import { addHeads, headMatrix, headOf, setHead } from "./heads"
import { hasRoom, send } from "./instances"
import { Movers } from "./moves"
import type { Stance } from "./poses"

const FEATHERS = [
  0x2f55c8, 0xd23b36, 0x2f9a48, 0xf08a28, 0x7d45b5, 0xe870ad, 0x2aa6b8, 0x3b3f4a, 0xe9c22f, 0x8a5a34,
].map((color) => new THREE.Color(color))
/** The master in the Dojo is all in grey. */
export const ROBE = 0x4b5563
const MASTER = new THREE.Color(ROBE)
const WHITE = new THREE.Color(0xf8fbff)

export interface Place {
  x: number
  y: number
  z: number
  /** The direction to face. 0 is toward the front of the map, a quarter turn is to the right. */
  heading: number
  /** How it leans to stand square on a slope it rides: the turn from straight up to the way the slope faces. */
  tilt?: THREE.Quaternion | undefined
  /** Where the one is that it has company from: the direction there. */
  toward?: number | undefined
}

const UPRIGHT = new THREE.Vector3(0, 1, 0)

/**
 * The turn from upright to square on the surface, easing from the last step's to the next's. Undefined when upright.
 * Fills in `normal` with the way the surface faces there, and `tilt` with the turn, rather than make new ones.
 */
export function leaning(
  { fromNormal: from, toNormal: to, progress }: Pick<Walker, "fromNormal" | "toNormal" | "progress">,
  normal: THREE.Vector3,
  tilt: THREE.Quaternion,
): THREE.Quaternion | undefined {
  normal.set(
    from.x + (to.x - from.x) * progress,
    from.y + (to.y - from.y) * progress,
    from.z + (to.z - from.z) * progress,
  )
  if (from.y === 1 && to.y === 1) return undefined
  return tilt.setFromUnitVectors(UPRIGHT, normal.normalize())
}

/** Lifts a penguin `height` off the surface it stands on, which faces the way of `normal`, as a board under it does. */
export function standOn(place: Place, normal: THREE.Vector3, height: number) {
  place.x += normal.x * height
  place.y += normal.y * height
  place.z += normal.z * height
}

const whole = new THREE.Matrix4()
const body = new THREE.Matrix4()
const matrix = new THREE.Matrix4()
const position = new THREE.Vector3()
const rotation = new THREE.Quaternion()
const angles = new THREE.Euler(0, 0, 0, "YXZ")
const scale = new THREE.Vector3()

/**
 * Sets a matrix to a place, turns about the X, Y and Z axes, and a height. It takes numbers rather than lists, which
 * would be made anew for every limb of every penguin in every frame.
 */
function compose(
  target: THREE.Matrix4,
  x: number,
  y: number,
  z: number,
  aboutX: number,
  aboutY: number,
  aboutZ: number,
  height = 1,
) {
  return target.compose(
    position.set(x, y, z),
    rotation.setFromEuler(angles.set(aboutX, aboutY, aboutZ)),
    scale.set(1, height, 1),
  )
}

/** The body and what is worn on it, such as Santa's suit. */
const withBody = () => matrix.copy(body)
const leftFlipper = (stance: Stance, { x, y, z }: THREE.Vector3) => {
  compose(matrix, x, y, z, -stance.leftForward, 0, stance.leftOut).premultiply(body)
}
const rightFlipper = (stance: Stance, { x, y, z }: THREE.Vector3) => {
  compose(matrix, x, y, z, -stance.rightForward, 0, -stance.rightOut).premultiply(body)
}

/** Each limb's own movement around its joint. Flippers hang from the body; feet stay on the ground when it bows. */
const LIMBS: Record<LimbName, (stance: Stance, joint: THREE.Vector3) => void> = {
  penguin: withBody,
  leftFlipper,
  rightFlipper,
  santa: withBody,
  santaLeftFlipper: leftFlipper,
  santaRightFlipper: rightFlipper,
  leftFoot(stance, { x, y, z }) {
    const lift = stance.leftToes * 0.025
    compose(matrix, x, y + lift, z + stance.leftStep, -stance.leftToes, 0, 0).premultiply(whole)
  },
  rightFoot(stance, { x, y, z }) {
    const lift = stance.rightToes * 0.025
    compose(matrix, x, y + lift, z + stance.rightStep, -stance.rightToes, 0, 0).premultiply(whole)
  },
}

/** At Christmas, one penguin in fifty is Santa. */
const SANTA_CHANCE = 1 / 50

/**
 * Draws a crowd of penguins in a few draw calls. Call `clear`, then `place` for each one to be seen, then `show`. Each
 * keeps its color as long as it keeps its number. At Christmas some numbers are Santa, chosen at the start: the parts of
 * his suit are drawn for those alone, so nobody else pays for them. Those far away can be drawn from simpler limbs.
 */
export class PenguinLayer {
  readonly group = new THREE.Group()
  /** `onlySantas` for the parts of Santa's suit, and `isFar` for the limbs of those far away. */
  readonly #limbs: {
    name: LimbName
    joint: THREE.Vector3
    mesh: THREE.InstancedMesh
    onlySantas: boolean
    isFar: boolean
    /** How each one holds its head, for the limbs that it is part of. */
    heads?: THREE.InstancedBufferAttribute | undefined
  }[]
  readonly #movers = new Movers()
  readonly #santas = new Set<number>()

  /** `random` decides who is Santa. */
  constructor(limbs: readonly Limb[], most: number, random = Math.random, farLimbs: readonly Limb[] = []) {
    // Only at Christmas is there a suit to wear.
    const hasSuit = limbs.some(({ name }) => name === "santa")
    for (let i = 0; i < most; i++) if (hasSuit && random() < SANTA_CHANCE) this.#santas.add(i)
    this.#limbs = [...limbs, ...farLimbs].map(({ name, joint, geometry, material }, k) => {
      const onlySantas = name.startsWith("santa")
      const isFar = k >= limbs.length
      const room = onlySantas ? this.#santas.size : most
      const mesh = new THREE.InstancedMesh(geometry, material, room)
      const heads = (name === "penguin" || name === "santa") && !isFar ? addHeads(mesh, room) : undefined
      // The model leaves the feathers uncolored, so each penguin gets its own. Setting one makes the list that holds them all.
      if (!material.vertexColors) mesh.setColorAt(0, FEATHERS[0]!)
      // Its belly, face, feet and hat are all within the shadow of its feathers, or as good as. Santa's sack is not.
      mesh.castShadow = !material.vertexColors || name === "santa"
      mesh.frustumCulled = false // they roam, so a fixed outline would be wrong
      mesh.count = 0
      return { name, joint, mesh, onlySantas, isFar, heads }
    })
    this.group.add(...this.#limbs.map(({ mesh }) => mesh))
  }

  clear() {
    for (const { mesh } of this.#limbs) mesh.count = 0
  }

  /** Forgets how everyone was standing, for when others come in their place. */
  forget() {
    this.#movers.forget()
  }

  /**
   * Puts one penguin somewhere. `time` is how long it has held the pose, and `seconds` how long since the last frame.
   * One that is not `inView` isn't drawn, and starts afresh when it is again. Santa is never `far`, so that his suit goes
   * with him. One that plays a snowman `isWhite`, and never Santa.
   */
  place(
    i: number,
    place: Place,
    pose: Pose,
    time: number,
    seconds: number,
    inView: boolean = true,
    far: boolean = false,
    isWhite: boolean = false,
  ) {
    if (!inView) return this.#movers.lose(i)
    const isSanta = this.#santas.has(i) && pose !== "teach" && !isWhite
    const isSimple = far && !isSanta
    this.#movers.move(i, place, pose, time, seconds, isSimple)
    const { now } = this.#movers
    const { x, y, z, tilt } = place

    const color = isWhite ? WHITE : pose === "teach" ? MASTER : FEATHERS[i % FEATHERS.length]!
    compose(whole, x, y + now.hop, z, 0, now.turn, 0)
    // Leaning square to a slope about its feet: compose has just left the place, turn and size in these.
    if (tilt) whole.compose(position, rotation.premultiply(tilt), scale)
    compose(body, 0, now.lift, 0, now.bow, 0, -now.lean, 1 + now.stretch).premultiply(whole)
    headOf(now)
    for (const { name, joint, mesh, onlySantas, isFar, heads } of this.#limbs) {
      if (isFar !== isSimple || (onlySantas && !isSanta) || !hasRoom(mesh)) continue
      LIMBS[name](now, joint)
      if (heads) setHead(heads, mesh.count)
      if (mesh.instanceColor) mesh.setColorAt(mesh.count, color)
      mesh.setMatrixAt(mesh.count++, matrix)
    }
  }

  /** Whether the one with this number has Santa's suit on, over which nothing else fits. */
  isSanta(i: number) {
    return this.#santas.has(i)
  }

  /** Fills in where the body of the one placed last is, or its head, and how it leans, for what it wears. */
  bodyAt(place: Place, isHead = false) {
    matrix.copy(body)
    if (isHead) matrix.multiply(headMatrix)
    matrix.decompose(position, rotation, scale)
    place.x = position.x
    place.y = position.y
    place.z = position.z
    place.heading = 0 // which the turn has in it
    place.tilt = (place.tilt ?? new THREE.Quaternion()).copy(rotation)
  }

  show() {
    for (const { mesh, heads } of this.#limbs) send(mesh, heads)
  }
}
