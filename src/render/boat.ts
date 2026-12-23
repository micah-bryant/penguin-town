import * as THREE from "three"
import { BERTH, BOAT_SIZE, type Craft, HITCH, type Moment, rideAt, ROPE } from "../sim/boat"
import { SEA_LEVEL } from "../sim/coast"
import type { Thing } from "../sim/layout"
import { islandPoints, type Point3 } from "../sim/plan"
import type { Model } from "./assets"
import type { Bits } from "./held"
import type { Place } from "./penguins"
import { PropLayer } from "./props"

const [HEMP, FOAM] = [0xcdb57e, 0xffffff]
const TUBE = { ahead: 0, up: 0, size: 1.6 }
const AT_IT = { ahead: 0, up: 0, size: BOAT_SIZE }
/** How high over the boat's keel the rope is tied at its stern; and where, over the tube's middle, at the other end. */
const STERN_UP = 0.3 * BOAT_SIZE
const TUBE_UP = 0.09
/** The stiff pieces the rope is made of. */
const PIECES = 7
/** From the bollards on the pier, seen from the Dock, to the cleats of the boat: BOLLARDS and CLEATS in the models. */
const MOORINGS = [-0.075, 0.6].map((along, i) => ({
  bollard: [-1.62, BERTH[1] / BOAT_SIZE + along, 0.17] as const,
  cleat: { right: [0.375, 0.2][i]! * BOAT_SIZE, up: 0.385 * BOAT_SIZE, ahead: along * BOAT_SIZE },
}))
/** The foam behind the boat: how old the last of it is, in seconds, how far apart, and how fast it spreads. */
const WAKE = { lasts: 2.6, every: 0.16, spreads: 0.36 }
/** How wide each trail of it starts: the boat's left, middle and right one, and the tube's. */
const WIDTHS = [0.36, 0.62, 0.36, 0.36]

/** Something afloat as a place to draw at, with the turn that its leaning gives it. */
interface Deck extends Place {
  tilt: THREE.Quaternion
}

const yaw = new THREE.Quaternion()
const angles = new THREE.Euler(0, 0, 0, "YXZ")
const UP = new THREE.Vector3(0, 1, 0)
const offset = new THREE.Vector3()

/** On the water, so far behind the middle of something afloat and to its left. */
function behind({ x, z, heading }: Craft, left: number, back: number): Point3 {
  const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
  return { x: x + cos * left - sin * back, y: SEA_LEVEL, z: z - sin * left - cos * back }
}

/** Puts something afloat in a place, leaning as it does. */
function setDeck(deck: Deck, { x, y, z, heading, lean, lift }: Craft) {
  Object.assign(deck, { x, y, z, heading })
  deck.tilt.setFromEuler(angles.set(-lift, heading, lean)).multiply(yaw.setFromAxisAngle(UP, -heading))
}

const newDeck = (): Deck => ({ x: 0, y: 0, z: 0, heading: 0, tilt: new THREE.Quaternion() })

/**
 * The Dock's speedboat with its tube, which both lie at the pier until the boat goes out for a ride: with the ropes, the
 * foam behind them, and the penguins aboard.
 */
export class BoatLayer {
  readonly #boat: PropLayer
  readonly #dock: Thing
  readonly #atPier: Moment
  #now: Moment
  #sailing: number | undefined
  readonly #decks = { boat: newDeck(), tube: newDeck() }
  readonly #moorings: { bollard: Point3; cleat: Point3 }[]

  constructor(boat: Model, dock: Thing) {
    this.#boat = new PropLayer(boat, 1)
    this.#dock = dock
    this.#now = this.#atPier = rideAt(dock)
    setDeck(this.#decks.boat, this.#now.boat)
    const toIsland = islandPoints(dock)
    this.#moorings = MOORINGS.map(({ bollard, cleat: { right, up, ahead } }) => ({
      bollard: toIsland(bollard),
      cleat: this.#on("boat", -right, up, ahead),
    }))
  }

  get mesh(): THREE.InstancedMesh {
    return this.#boat.mesh
  }

  /** A point on the boat or the tube: so far to its left, up and ahead. */
  #on(part: "boat" | "tube", side: number, up: number, ahead: number): Point3 {
    const { x, y, z, heading, tilt } = this.#decks[part]
    const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
    offset.set(sin * ahead + cos * side, up, cos * ahead - sin * side).applyQuaternion(tilt)
    return { x: x + offset.x, y: y + offset.y, z: z + offset.z }
  }

  /** Draws them, so many seconds into a ride, or at the pier. */
  draw(bits: Bits, tubes: PropLayer, sailing: number | undefined) {
    this.#sailing = sailing
    this.#now = sailing === undefined ? this.#atPier : rideAt(this.#dock, sailing)
    setDeck(this.#decks.boat, this.#now.boat)
    setDeck(this.#decks.tube, this.#now.tube)
    this.#boat.clear()
    this.#boat.add(this.#decks.boat, AT_IT)
    this.#boat.show()
    tubes.add(this.#decks.tube, TUBE)
    const [stern, tube] = [this.#on("boat", 0, STERN_UP, -HITCH), this.#on("tube", 0, TUBE_UP, 0.28)]
    this.#addRope(bits, stern, tube, ROPE - 0.28)
    if (sailing === undefined)
      for (const { bollard, cleat } of this.#moorings)
        this.#addRope(bits, bollard, cleat, Math.hypot(bollard.x - cleat.x, bollard.y - cleat.y, bollard.z - cleat.z))
    else this.#addWake(bits, sailing)
  }

  /** A rope between two points. What it has too much lies on the water in a bow, out to sea from the pier. */
  #addRope(bits: Bits, from: Point3, to: Point3, long: number) {
    const far = Math.hypot(to.x - from.x, to.z - from.z)
    const bow = Math.sqrt(Math.max(0, long - far) * far * 0.375)
    const out = (this.#dock.turn * Math.PI) / 180
    const at = (share: number): Point3 => {
      const slack = 4 * share * (1 - share)
      const down = Math.max(SEA_LEVEL + 0.02, from.y + (to.y - from.y) * share - slack * (0.04 + bow))
      return {
        x: from.x + (to.x - from.x) * share + Math.sin(out) * bow * slack,
        y: share === 0 || share === 1 ? from.y + (to.y - from.y) * share : down,
        z: from.z + (to.z - from.z) * share + Math.cos(out) * bow * slack,
      }
    }
    for (let k = 0, a = at(0); k < PIECES; k++) {
      const b = at((k + 1) / PIECES)
      const [dx, dy, dz] = [b.x - a.x, b.y - a.y, b.z - a.z]
      const length = Math.hypot(dx, dy, dz)
      const place = { ...a, heading: Math.atan2(dx, dz) }
      bits.from(place).add("stick", HEMP, 0, 0, 0, 0.03, length, 0.03, Math.acos(dy / length))
      a = b
    }
  }

  /** White water where the boat and the tube have just been, wider and thinner the longer ago. */
  #addWake(bits: Bits, sailing: number) {
    // From one point to the next, which stay where they are rather than come along.
    let before: Point3[] | undefined
    for (let k = Math.floor(sailing / WAKE.every); k >= 0 && k * WAKE.every > sailing - WAKE.lasts; k--) {
      const then = k * WAKE.every
      const age = sailing - then
      const { boat, tube, speed } = rideAt(this.#dock, then)
      const points = [-1, 0, 1].map((side) => behind(boat, side * (0.36 + age * WAKE.spreads), 0.8 * BOAT_SIZE))
      points.push(behind(tube, 0, 0.1))
      for (const [i, point] of points.entries()) {
        const next = before?.[i]
        const lasts = i === 1 ? 1.1 : i === 3 ? 1.3 : WAKE.lasts
        if (!next || age > lasts || speed < 0) continue // none while it backs out
        const [dx, dz] = [next.x - point.x, next.z - point.z]
        const far = Math.hypot(dx, dz)
        const size = Math.min(1, far / WAKE.every / 3.2) * (1 - age / lasts) * WIDTHS[i]!
        if (size < 0.03) continue
        const place = { x: point.x, y: SEA_LEVEL, z: point.z, heading: Math.atan2(dx, dz) }
        bits.from(place).add("ball", FOAM, 0, 0, far / 2, size, 0.25 * size, far * 1.9)
      }
      before = points
    }
  }

  /** Moves a penguin from its seat at the pier to where that is now. */
  carry(where: Place, part: "wheel" | "stern" | "tube") {
    if (this.#sailing === undefined) return
    const craft = part === "tube" ? "tube" : "boat"
    const moored = this.#atPier[craft]
    const [dx, dz] = [where.x - moored.x, where.z - moored.z]
    const [sin, cos] = [Math.sin(moored.heading), Math.cos(moored.heading)]
    const at = this.#on(craft, dx * cos - dz * sin, where.y - moored.y, dx * sin + dz * cos)
    Object.assign(where, at)
    where.heading += this.#now[craft].heading - moored.heading
    where.tilt = this.#decks[craft].tilt
  }
}
