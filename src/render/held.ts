import * as THREE from "three"
import { CHRISTMAS } from "../christmas"
import { BALL } from "../sim/ball"
import { SEA_LEVEL } from "../sim/coast"
import { BLADE } from "../sim/hockey"
import { BOARD } from "../sim/fourInARow"
import { PAPER_BASKET } from "../sim/lessons"
import type { Disc, Point3, Trace } from "../sim/plan"
import { between, BLEND, BREW, CAN, COOKING, type Pose, RALLY, READY, TURNS, TYPING } from "../sim/pose"
import { NEWSPAPER } from "../sim/press"
import { hasRoom, send } from "./instances"
import { flameTongue, speakerCone } from "./moving"
import { type Place, ROBE } from "./penguins"
import {
  baking,
  biting,
  brewing,
  digging,
  drinkingCan,
  drying,
  dueling,
  fitting,
  FLIES,
  flying,
  frying,
  HIT,
  leafing,
  maracasAt,
  mixing,
  munching,
  type Offset,
  pressing,
  pulling,
  shaking,
  sinceMixed,
  shovelAt,
  sipping,
  spying,
  snacking,
  stroking,
  TO_BASKET,
  TOSS,
  TOSSES,
  typing,
  wiping,
} from "./poses"

/** What little things are put together from, each one unit big. A stick stands on its end; the others are round their middle. A light is a box that shines, a glow a round one, glass a box to look through, and a cone stands on its base. A flare is upright and round, and adds its color to what is behind it, most in its middle. A beam does so too, and falls out of a lamp, wider and fainter toward its lower end. A splash is water that lies flat. */
const FORMS = {
  ball: () => new THREE.SphereGeometry(0.5, 9, 6),
  stick: () => new THREE.CylinderGeometry(0.5, 0.5, 1, 8).translate(0, 0.5, 0),
  cone: () => new THREE.ConeGeometry(0.5, 1, 10).translate(0, 0.5, 0),
  box: () => new THREE.BoxGeometry(1, 1, 1),
  light: () => new THREE.BoxGeometry(1, 1, 1),
  glass: () => new THREE.BoxGeometry(1, 1, 1),
  glow: () => new THREE.CylinderGeometry(0.5, 0.5, 1, 28),
  // Half a light, cut from corner to corner, with its right angle at -X and -Z.
  halfLight: () =>
    new THREE.ExtrudeGeometry(
      new THREE.Shape([new THREE.Vector2(-0.5, 0.5), new THREE.Vector2(-0.5, -0.5), new THREE.Vector2(0.5, 0.5)]),
      { depth: 1, bevelEnabled: false },
    )
      .rotateX(-Math.PI / 2)
      .translate(0, -0.5, 0),
  // A sixth of a ball, from end to end along Z.
  wedge: () => new THREE.SphereGeometry(0.5, 2, 7, 0, Math.PI / 3).rotateX(Math.PI / 2),
  // Upright and round, as a window is.
  disc: () => new THREE.CylinderGeometry(0.5, 0.5, 1, 20).rotateX(Math.PI / 2),
  speaker: speakerCone,
  flame: flameTongue,
  flare: () => {
    const round = new THREE.CircleGeometry(0.5, 28)
    const shades = Array.from({ length: round.getAttribute("position").count }, (_, i) => Array(3).fill(i ? 0 : 1))
    return round.setAttribute("color", new THREE.Float32BufferAttribute(shades.flat(), 3))
  },
  beam: () => {
    const cone = new THREE.CylinderGeometry(0.093, 0.5, 1, 40, 6, true).translate(0, -0.5, 0)
    const corners = cone.getAttribute("position")
    const shades = Array.from({ length: corners.count }, (_, i) => Array(3).fill((1 + corners.getY(i)) ** 2.4))
    return cone.setAttribute("color", new THREE.Float32BufferAttribute(shades.flat(), 3))
  },
  splash: () => {
    const edge = Array.from({ length: 48 }, (_, k) => {
      const turn = (k * Math.PI) / 24
      const far = 0.37 + 0.07 * Math.sin(turn * 3 + 0.6) + 0.045 * Math.sin(turn * 5) + 0.03 * Math.sin(turn * 8 + 2)
      return new THREE.Vector2(Math.cos(turn) * far, Math.sin(turn) * far)
    })
    return new THREE.ShapeGeometry(new THREE.Shape(edge)).rotateX(-Math.PI / 2)
  },
}
export type Form = keyof typeof FORMS
const SHINES = new Set<Form>(["light", "glow", "halfLight", "flare", "flame", "beam"])
const ADDS = { transparent: true, depthWrite: false, vertexColors: true, blending: THREE.AdditiveBlending }
/** What some forms are made of besides. */
const LOOKS: Partial<Record<Form, THREE.MeshBasicMaterialParameters>> = {
  glass: { transparent: true, opacity: 0.55, depthWrite: false },
  speaker: { vertexColors: true },
  flare: ADDS,
  beam: ADDS,
}

const matrix = new THREE.Matrix4()
const position = new THREE.Vector3()
const rotation = new THREE.Quaternion()
const scale = new THREE.Vector3()
const angles = new THREE.Euler(0, 0, 0, "YXZ")
const tint = new THREE.Color()

/**
 * Balls, sticks, cones and boxes of any size and color, for everything small that penguins hold, throw or leave behind. Each
 * form is drawn at once, however many things are made of it.
 */
export class Bits {
  readonly #meshes: Record<Form, THREE.InstancedMesh>
  #place: Place = { x: 0, y: 0, z: 0, heading: 0 }

  constructor(most: number) {
    const mesh = (form: Form) => {
      const made = new THREE.InstancedMesh(
        FORMS[form](),
        SHINES.has(form)
          ? new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, ...LOOKS[form] })
          : new THREE.MeshLambertMaterial(LOOKS[form]),
        most,
      )
      made.setColorAt(0, tint) // makes room for the colors
      made.castShadow = !SHINES.has(form) && form !== "glass" && form !== "speaker"
      made.frustumCulled = false
      made.count = 0
      return made
    }
    this.#meshes = {
      ball: mesh("ball"),
      stick: mesh("stick"),
      cone: mesh("cone"),
      box: mesh("box"),
      light: mesh("light"),
      glow: mesh("glow"),
      halfLight: mesh("halfLight"),
      wedge: mesh("wedge"),
      glass: mesh("glass"),
      disc: mesh("disc"),
      flare: mesh("flare"),
      speaker: mesh("speaker"),
      flame: mesh("flame"),
      beam: mesh("beam"),
      splash: mesh("splash"),
    }
  }

  get meshes(): THREE.InstancedMesh[] {
    return Object.values(this.#meshes)
  }

  clear() {
    for (const mesh of this.meshes) mesh.count = 0
  }

  /** Where that is, for things that each move in a time of their own. */
  get origin(): Readonly<Place> {
    return this.#place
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
    if (!hasRoom(mesh)) return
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
    for (const mesh of this.meshes) send(mesh)
  }
}

const [SNOW, SHADE, FOAM, DROP] = [0xf8fbff, 0xc6d3ea, 0xffffff, 0xbfe8f7]
const [WOOD, STEEL, RED, PAPER, IRON, HOLE] = [0x8a5a34, 0x9fb0c0, 0xd8322e, 0xfdfbf2, 0x7a7b6e, 0x2b2b2f]
const AMBERS = [0xf0a02e, 0xffd070, 0xc87f22]
const [FISH, STICK] = [0xf08a35, 0xb5793f]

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

/** How high a penguin that looks out of the manhole holds its cover: just over its head, a Santa hat on that included. */
const LID = 0.51
/** How high the top of the open hole is drawn, which is over the cover that lies there. */
const HOLE_TOP = 0.036

const [CARD, FLAME, GLOW, WAVE] = [0x2f62a8, 0xf0701e, 0xffd23e, 0x3f9fe0]
const FACES = { fire: RED, water: WAVE, snow: 0xe4f0fb }
/** What flies about when each hits, and how high. */
const BURSTS = {
  fire: { color: FLAME, high: 0.4 },
  water: { color: WAVE, high: 0.3 },
  snow: { color: SNOW, high: 0.2 },
}
/** How far apart the two in a duel stand. */
export const OPPONENT = 0.87

/** Where the pan on a stove is, seen from whoever fries something in it. */
const PAN = { up: 0.345, ahead: 0.29 }
const [GOO, SMOKE] = [0x5fe06a, 0xbfeec4]
const [STRAW, BAND] = [0xdcc07c, 0x8f3a2e]
const [BRASS, TENNIS] = [0xd9a514, 0xd2ee3c]
const [DOUGH, CHEESE, SAUSAGE] = [0xf3dfb2, 0xf2c443, 0xb5301c]
/** How the crust of a pizza looks before and after it is baked. */
const [RAW, BAKED, paint] = [new THREE.Color(DOUGH), new THREE.Color(0xd99a4a), new THREE.Color()]

const HATS = [0xf07ab8, 0x5fd0e8, 0xe9c22f, 0x8a5ac0]
const [BUN, MEAT, LETTUCE] = [0xdb9a4c, 0x6b3a22, 0x6fbf45]
/** How high the seat of the Mall's bench is: SEAT in blender/furniture.py, enlarged. */
const BENCH = 0.238
/** From the bottom up, with how wide each is. */
const PARCELS = [
  { color: 0x5fd0e8, size: 0.25 },
  { color: 0xf07ab8, size: 0.22 },
  { color: 0xe9c22f, size: 0.2 },
  { color: 0x8a5ac0, size: 0.15 },
]

/** A flame, a splash or a snowball, so big. */
function addElement(bits: Bits, card: keyof typeof FACES, time: number, up: number, ahead: number, size: number) {
  if (card === "fire") {
    // A drop with its tip up, and yellow below.
    bits.add("ball", GLOW, 0, up - size * 0.2, ahead, size * 0.9)
    bits.add("ball", FLAME, 0, up, ahead, size)
    bits.add("cone", FLAME, 0, up + size * 0.1, ahead, size * 0.94, size * (1.2 + Math.sin(time * 21) * 0.15))
  } else if (card === "water") {
    bits.add("ball", WAVE, 0, up, ahead, size)
    spray(bits, time, DROP, 0, up, ahead, size * 0.3, 0.1)
  } else bits.add("ball", SNOW, 0, up, ahead, size)
}

/** What a penguin has in its flippers, or stirs up, in each of the poses that go with something. */
const HELD: Partial<
  Record<Pose, (bits: Bits, time: number, place: Place, color: number | undefined, water: number, head: Place) => void>
> = {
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
  swim(bits, time, { y }, _, water) {
    if (y > water + 0.03) return // leaping
    // Its wake.
    const wave = Math.sin(time * 5) * 0.03
    for (const side of [-1, 1])
      bits.add("ball", FOAM, side * (0.17 + wave), 0.005, 0.12 - wave, 0.1, 0.03, 0.3, 0, side * -0.35)
    bits.add("ball", FOAM, 0, 0.005, -0.1, 0.16, 0.05, 0.16)
  },
  // Two wings and a fold below, in a long bow across the class and into the waste basket.
  plane(bits, time, { x, y, z, heading }) {
    const { flown } = flying(time)
    if (flown === 1) return
    const [sin, cos, right, back] = [Math.sin(heading), Math.cos(heading), PAPER_BASKET.x - x, PAPER_BASKET.z - z]
    const [toSide, toAhead] = [right * cos - back * sin + 0.16, right * sin + back * cos - 0.14]
    const side = -0.16 + toSide * THREE.MathUtils.smoothstep(flown, 0, 1)
    const up = 0.44 + (PAPER_BASKET.y - y - 0.44) * flown + Math.sin(flown * Math.PI) * 0.6
    const ahead = 0.14 + toAhead * flown
    // It looks where it flies, and leans into its bow.
    const turn = Math.atan2(toSide * 6 * flown * (1 - flown), toAhead)
    const [tip, lean] = [-0.35 + flown * 1.2, -turn * 0.5 * Math.cos(flown * Math.PI)]
    for (const wing of [-1, 1])
      bits.add(
        "box",
        PAPER,
        side + wing * 0.045 * Math.cos(turn),
        up - wing * 0.045 * Math.sin(lean),
        ahead - wing * 0.045 * Math.sin(turn),
        0.09,
        0.006,
        0.22,
        tip,
        turn,
        lean + wing * 0.25,
      )
    bits.add("box", PAPER, side, up - 0.02, ahead, 0.006, 0.045, 0.22, tip, turn, lean)
  },
  // In front of its belly, or at its eye, from where it goes along with the head. It comes from below, behind the wall of the nest.
  spyglass(bits, time, _, __, ___, head) {
    const { up, out } = spying(time)
    if (out === 0) return
    bits.from(head)
    const [far, high, tip] = [0.17 - up * 0.045, 0.05 + out * 0.15 + up * 0.195, 0.85 * out + up * 0.72] // upright as it comes out, clear of the wall
    const at = (along: number) => [0.045 * up, high + Math.cos(tip) * along, far + Math.sin(tip) * along] as const
    for (const [from, wide, long, color] of [
      [0, 0.05, 0.075, 0x3a3844],
      [0.07, 0.062, 0.08, 0x4a4856],
      [0.145, 0.078, 0.075, 0x3a3844],
      [0.065, 0.07, 0.014, 0xe8b830],
      [0.14, 0.084, 0.014, 0xe8b830],
      [0.212, 0.09, 0.014, 0xe8b830],
    ] as const)
      bits.add("stick", color, ...at(from), wide, long, wide, tip)
  },
  // Dust, and splinters of amber that come loose.
  drill(bits, time) {
    for (let k = 0; k < 6; k++) {
      const t = (time * 0.9 + k * 0.381) % 1
      const [turn, far] = [k * 2.4 + Math.floor(time * 0.9 + k * 0.381), 0.05 + t * 0.2]
      const [side, ahead] = [Math.sin(turn) * far, 0.3 + Math.cos(turn) * far * 0.6]
      if (k % 2) bits.add("ball", 0xaab8cf, side, 0.03 + t * 0.12, ahead, 0.1 * Math.sin(Math.PI * t))
      else bits.add("cone", AMBERS[k / 2]!, side, 0.02 + 1.1 * t * (1 - t), ahead, 0.035, 0.07, 0.035, t * 7, turn)
    }
  },
  // A flask with something green in it, which bubbles more and more and ends in a cloud.
  // A spatula, and the pancake in the pan before it, which turns over in the air: the stove in blender/home.py.
  fry(bits, time) {
    const { up, swings } = frying(time)
    const high = PAN.up + 1.5 * up * (1 - up)
    const poured = between(time, 0.5, 1.2) // not before the cook has turned to the pan
    if (poured) {
      bits.add("stick", 0xf2c878, 0, high, PAN.ahead, 0.15 * poured, 0.016, 0.15 * poured, up * Math.PI * 3)
      bits.add("stick", 0xd9984a, 0, high + 0.001, PAN.ahead, 0.135 * poured, 0.017, 0.135 * poured, up * Math.PI * 3)
    }
    const stir = Math.sin(time * 5) * 0.012 * (1 - swings)
    bits.add("stick", WOOD, 0.09, PAN.up + 0.052 + swings * 0.02, PAN.ahead + stir, 0.02, 0.2, 0.02, -0.3, 0, -1.15)
  },
  mix(bits, time) {
    const { shake, puff } = mixing(time)
    if (puff === undefined) {
      const up = 0.24 + shaking(time, shake)
      bits.add("ball", GOO, 0, up, 0.29, 0.13, 0.12)
      bits.add("stick", STEEL, 0, up + 0.04, 0.29, 0.045, 0.09)
      return spray(bits, time, GOO, 0, up + 0.12, 0.29, 0.02 + shake * 0.035, 0.05 + shake * 0.14)
    }
    if (puff > 3) return
    const size = (0.16 + Math.min(1, puff * 2) * 0.2) * Math.min(1, (3 - puff) / 1.2)
    for (let k = 0; k < 5; k++) {
      const [side, ahead] = [Math.sin(k * 2.4) * 0.17, 0.27 + Math.cos(k * 2.4) * 0.13]
      bits.add("ball", k % 2 ? GOO : SMOKE, side, 0.45 + puff * 0.14 + (k % 3) * 0.08, ahead, size)
    }
  },
  propel(bits, time, _, __, ___, head) {
    bits.from(head)
    if (!CHRISTMAS) bits.add("ball", RED, 0, 0.47, 0, 0.17, 0.09, 0.17)
    bits.add("stick", STEEL, 0, 0.46, 0, 0.022, 0.14)
    for (const turn of [0, Math.PI / 2])
      bits.add("box", GLOW, 0, 0.6 + turn * 0.002, 0, 0.5, 0.012, 0.055, 0, time * 22 + turn)
  },
  // A hair dryer, and the warm air from it.
  style(bits, time) {
    const side = -0.17 - drying(time) * 0.25
    bits.add("stick", IRON, side, 0.33, 0.25, 0.08, 0.14, 0.08, Math.PI / 2)
    bits.add("box", HOLE, side, 0.29, 0.28, 0.03, 0.09, 0.035)
    for (const k of [0, 0.5]) {
      const t = (time * 1.7 + k) % 1
      bits.add("ball", FOAM, side, 0.34 + t * 0.03, 0.4 + t * 0.16, 0.03 + t * 0.03)
    }
  },
  // Foam on the head of whoever sits before it, and bubbles that rise from it.
  shampoo(bits, time) {
    for (let k = 0; k < 6; k++)
      bits.add(
        "ball",
        FOAM,
        Math.sin(k * 2.4) * 0.07 - 0.04, // clear of its eyes
        0.45 + (k % 3) * 0.04,
        0.59 + Math.cos(k * 2.4) * 0.08,
        0.13 + Math.sin(time * 5 + k) * 0.012,
      )
    spray(bits, time * 0.4, DROP, -0.04, 0.55, 0.59, 0.04, 0.2)
  },
  // A bar with a black weight at either end.
  press(bits, time) {
    const up = 0.33 + pressing(time) * 0.19
    const ahead = 0.185 - pressing(time) * 0.055
    bits.add("stick", STEEL, 0.38, up, ahead, 0.028, 0.76, 0.028, 0, 0, Math.PI / 2)
    for (const side of [-1, 1])
      bits.add("stick", HOLE, side * 0.31 + 0.035, up, ahead, 0.23, 0.07, 0.23, 0, 0, Math.PI / 2)
  },
  // A camera with a flash, which goes off now and then.
  photo(bits, time) {
    bits.add("box", HOLE, 0, 0.39, 0.23, 0.19, 0.12, 0.08)
    bits.add("stick", STEEL, 0, 0.385, 0.26, 0.085, 0.06, 0.085, Math.PI / 2)
    bits.add("light", PAPER, 0, 0.475, 0.23, 0.07, 0.04, 0.05)
    if (time % 4.5 > 3 && time % 4.5 < 3.14)
      bits.add("light", PAPER, 0, 0.475, 0.27, 0.24, 0.24, 0.02, 0, 0, Math.PI / 4)
  },
  // Its hat, or glasses at Christmas, when everybody has a hat already.
  fit(bits, time, _, __, ___, head) {
    const { isOn, round } = fitting(time)
    if (!isOn) return
    bits.from(head)
    const color = HATS[round % HATS.length]!
    if (!CHRISTMAS) {
      bits.add("stick", color, 0, 0.43, -0.01, 0.34, 0.018)
      bits.add("stick", HOLE, 0, 0.445, -0.01, 0.2, 0.03)
      return bits.add("stick", color, 0, 0.475, -0.01, 0.19, 0.1)
    }
    for (const side of [-0.052, 0.052]) bits.add("ball", color, side, 0.37, 0.13, 0.105, 0.09, 0.03)
    bits.add("box", HOLE, 0, 0.39, 0.13, 0.2, 0.014, 0.014)
  },
  // A burger, which gets smaller.
  munch(bits, time) {
    const { up, bites } = munching(time)
    const size = 1 - Math.min(9, bites) / 10
    addBurger(bits, 0.2 + up * 0.055, 0.25 - up * 0.035, 0.55 + size * 0.45)
  },
  duel(bits, time) {
    const { t, card, isWinner, bow } = dueling(time)
    const [sin, cos] = [Math.sin(bow), Math.cos(bow)]
    // A fan of cards in one flipper, and the one it plays, which goes down before it.
    for (const k of [-1, 0, 1])
      bits.add(
        "box",
        CARD,
        0.2 + k * 0.045,
        0.27 * cos - 0.21 * sin,
        0.21 * cos + 0.27 * sin,
        0.075,
        0.11,
        0.008,
        bow - 0.3,
        0,
        -k * 0.35,
      )
    if (t > 1.9 && t < 5.1) {
      const down = Math.min(1, (t - 1.9) / 0.3)
      bits.add("box", FACES[card], -0.1 * (1 - down), 0.4 * (1 - down) + 0.012, 0.3, 0.12, 0.012, 0.17)
    }
    if (!isWinner || t < 2.3 || t > 4.7) return
    // What is on it rises, flies at the other one, and bursts there.
    const [rise, fly] = [Math.min(1, (t - 2.3) / 0.5), Math.max(0, (t - 2.8) / (HIT - 2.8))]
    if (fly < 1)
      return addElement(bits, card, time, 0.12 + rise * 0.33, 0.3 + fly * (OPPONENT - 0.4), 0.08 + rise * 0.14)
    const { color, high } = BURSTS[card]
    const size = 0.1 * Math.min(1, (4.7 - t) / 0.6)
    spray(bits, time, color, 0, 0.3, OPPONENT - 0.1, size, high)
    if (card === "fire") spray(bits, time + 0.4, GLOW, 0, 0.25, OPPONENT - 0.1, size * 0.7, high)
  },
  // A robe down to its feet, tied with a belt, a white beard, and a wide straw hat, unless it is Christmas.
  teach(bits, _, __, ___, ____, head) {
    bits.add("ball", ROBE, 0, 0.15, 0.02, 0.43, 0.36, 0.44)
    bits.add("stick", BAND, 0, 0.13, 0.02, 0.47, 0.025, 0.48)
    bits.add("ball", PAPER, 0, 0.21, 0.2, 0.13, 0.2, 0.08, -0.15)
    if (CHRISTMAS) return
    bits.from(head)
    bits.add("cone", STRAW, 0, 0.42, -0.02, 0.5, 0.17)
    bits.add("stick", BAND, 0, 0.42, -0.02, 0.45, 0.012)
  },
  cook(bits, _, __, ___, ____, head) {
    if (CHRISTMAS) return
    bits.from(head)
    bits.add("stick", PAPER, 0, 0.43, -0.01, 0.2, 0.09, 0.2)
    bits.add("ball", PAPER, 0, 0.54, -0.01, 0.27, 0.15, 0.27)
  },
  // Fruit that flies into the blender, where it lies in layers until all of it has the color of the smoothie, which then runs
  // into a glass that slides over the counter.
  blend(bits, time, _, color = RED) {
    const { whirls, pours, filled, slides, served, ends } = BLEND
    const fruit = [RED, color, GLOW]
    const share = (from: number, to: number) => Math.min(1, Math.max(0, (time - from) / (to - from)))
    const poured = share(pours, filled - 0.2)
    const isWhirling = time > whirls && time < pours
    for (const [k, start] of TOSSES.entries()) {
      const t = (time - start) / FLIES
      if (t > 0 && t < 1)
        bits.add(
          "ball",
          fruit[k]!,
          BLENDER.side + 0.1 * (1 - t),
          0.34 + t * (BLENDER.top - 0.34) + 1.5 * t * (1 - t),
          0.22 + t * (BLENDER.ahead - 0.22),
          0.095 - t * 0.02,
        )
      if (t < 1 || poured === 1) continue
      const tall = BLENDER.tall * 0.28 * (1 - poured)
      const shakes = isWhirling ? Math.sin(time * 31 + k * 2) * 0.008 : 0
      const isMixed = time > whirls + 0.7 + k * 0.7
      bits.add(
        "stick",
        isMixed ? color : fruit[k]!,
        BLENDER.side + shakes,
        BLENDER.up + k * tall,
        BLENDER.ahead - shakes,
        BLENDER.wide,
        tall,
        BLENDER.wide,
        0,
        isWhirling ? time * 17 : 0,
      )
    }
    addCloth(bits, sinceMixed(time), -0.15)
    if (time < pours - 0.4 || time >= ends) return
    const way = share(slides, served)
    addGlass(bits, 0.02 * (1 - way), COUNTER, BLENDER.ahead + way * 0.5, 0, color, poured)
    if (poured > 0 && poured < 1) bits.add("stick", color, 0.02, COUNTER + 0.02, BLENDER.ahead, 0.022, 0.14)
  },
  // Two wide sheets with a picture and lines on them, which come over from the other one and go back there.
  share(bits, time) {
    const t = time % (2 * TURNS.share)
    if (t > TURNS.share) return
    const away = Math.max(0, 1 - t / 0.4, 1 - (TURNS.share - t) / 0.4) * 0.12
    addOpenNewspaper(bits, 0.25 + away)
  },
  shiver(bits, time, _, color = DROP) {
    spray(bits, time, color, 0, 0.3, 0, 0.045, 0.25)
    spray(bits, time + 0.4, color, 0, 0.15, 0, 0.035, 0.2)
  },
  toast(bits, time) {
    bits.add("stick", WOOD, 0.1, 0.18, 0.12, 0.022, 0.36, 0.022, 1.35)
    bits.add("ball", time % 12 < 8 ? PAPER : 0xd9a05a, 0.1, 0.27, 0.5, 0.075, 0.075, 0.1)
  },
  read: (bits, time, _, color = 0x3a70b5) => addBook(bits, color, Math.min(1, (time % 6) / 0.7), 1),
  // The big book of stories.
  tell: (bits, time) => addBook(bits, RED, leafing(time), 1.4),
  // The page that comes up out of the typewriter line by line, and is thrown into the basket as a ball.
  type(bits, time) {
    const { torn, decides, thrown, lands } = TYPING
    const { t, lines, along } = typing(time)
    const share = (from: number, to: number) => Math.min(1, Math.max(0, (t - from) / (to - from)))
    if (t < decides) {
      const [out, side] = [share(torn, torn + 0.6), t < torn ? (along - 0.5) * 0.06 : 0]
      const tall = 0.03 + lines * 0.015
      const [ahead, up] = [
        TYPEWRITER.ahead + (PAGE.ahead - TYPEWRITER.ahead) * out,
        TYPEWRITER.up + tall / 2 + (PAGE.up - TYPEWRITER.up - tall / 2) * out + Math.sin(out * Math.PI) * 0.08,
      ]
      return addPage(bits, side, up, ahead, 0.15 - out * 0.9, tall + (PAGE.tall - tall) * out, Math.floor(lines))
    }
    const crumpled = share(decides, thrown - 0.7)
    if (crumpled < 1) {
      const shakes = Math.sin(t * 17) * 0.012
      const wide = 0.15 - crumpled * 0.075
      bits.add("ball", PAPER, shakes, CRUMPLED, PAGE.ahead, wide, wide, 0.075)
      return
    }
    if (t >= lands) return
    // Back over its right flipper, which has turned with it, and in a bow into the basket.
    const [lifted, flown] = [share(thrown - 0.7, thrown), share(thrown, lands)]
    const turned = -TO_BASKET * lifted
    const [far, right] = [PAGE.ahead - lifted * 0.05, lifted * 0.23]
    const [side, ahead] = [
      far * Math.sin(turned) - right * Math.cos(turned),
      far * Math.cos(turned) + right * Math.sin(turned),
    ]
    const up = CRUMPLED + lifted * 0.14
    bits.add(
      "ball",
      PAPER,
      side + (BASKET.side - side) * flown,
      up + (BASKET.up - up) * flown + flown * (1 - flown) * 1.1,
      ahead + (BASKET.ahead - ahead) * flown,
      0.075,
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
  // Upright in the earth between two loads, each of which falls on the heap at its left.
  shovel(bits, time, place, color = SHADE) {
    const { push, held, aside, isLoaded, fallen } = shovelAt(time)
    bits.from({ ...place, heading: place.heading + aside })
    const lean = 2.85 - held * 1.1 - push * 0.1
    const [up, ahead] = [0.05 - push * 0.04 + held * 0.14, 0.38 + held * 0.17]
    const [down, out] = [Math.cos(lean), Math.sin(lean)]
    bits.add("stick", WOOD, 0.03, up - down * 0.42, ahead - out * 0.42, 0.03, 0.36, 0.03, lean)
    bits.add("stick", STEEL, -0.03, up - down * 0.42, ahead - out * 0.42, 0.028, 0.12, 0.028, Math.PI / 2, Math.PI / 2)
    bits.add("box", STEEL, 0.03, up, ahead, 0.15, 0.18, 0.02, lean)
    if (isLoaded) bits.add("ball", color, 0.03, up + 0.035, ahead, 0.13, 0.02 + 0.06 * Math.min(1, held * 2), 0.13)
    if (fallen === undefined) return
    const [far, high] = [0.55 + 0.25 * fallen, 0.225 + 0.2 * fallen - 1.1 * fallen ** 2] // off its tip
    if (fallen < 0.6)
      bits.from({ ...place, heading: place.heading + 0.75 }).add("ball", color, 0.03, high, far, 0.12, 0.09)
  },
  wash(bits, time, _, wax) {
    if (wax !== undefined) return bits.add("box", wax, Math.sin(time * 4.5) * 0.12, 0.33, 0.36, 0.1, 0.05, 0.07)
    spray(bits, time, FOAM, 0, 0.27, 0.47, 0.07, 0.28)
    spray(bits, time * 0.7 + 0.3, DROP, 0, 0.26, 0.47, 0.04, 0.4)
  },
  snack(bits, time, _, color = 0xdba05a) {
    const { up } = snacking(time)
    const [high, ahead] = [0.185 + up * 0.055, 0.24 - up * 0.03]
    bits.add("box", RED, 0.07, high, ahead, 0.1, 0.1, 0.1)
    bits.add("ball", color, 0.07, high + 0.07, ahead, 0.13, 0.11, 0.13)
  },
  /** A mug, up at its beak while it sips, or a glass of something in a color of its own. */
  drink(bits, time, _, color) {
    const sip = sipping(time)
    const [up, ahead, tip] = [0.17 + sip * 0.08, 0.21 - sip * 0.02, -sip * 0.7]
    if (color !== undefined) return addGlass(bits, 0.04, up, ahead, tip * 0.5, color, 1 - time / 24)
    bits.add("stick", 0x6fc0ae, 0.04, up, ahead, 0.085, 0.085, 0.085, tip)
    bits.add("stick", 0x5b3a22, 0.04, up + 0.08, ahead - sip * 0.05, 0.07, 0.008, 0.07, tip)
    bits.add("box", 0x6fc0ae, 0.1, up + 0.045, ahead, 0.04, 0.045, 0.015, tip)
  },
  /** A slice of pizza, up at its beak for each bite. */
  eat(bits, time) {
    const { bite } = biting(time)
    const [side, up, ahead] = [0.06 - bite * 0.03, 0.19 + bite * 0.105, 0.25 - bite * 0.07]
    bits.add("box", 0xf2c653, side, up, ahead, 0.09, 0.02, 0.13, 0.25)
    bits.add("box", 0xd9a04a, side, up - 0.015, ahead + 0.07, 0.12, 0.035, 0.03, 0.25)
    for (const k of [0, 0.05])
      bits.add("ball", 0xa8321f, side - 0.03 + k, up + 0.012, ahead - 0.02 + k * 0.8, 0.035, 0.015)
  },
  /** A can, which drops in the machine, is taken out, drunk up and thrown into the bin beside that. */
  getCan(bits, time) {
    const { drops, taken, thrown, gone } = CAN
    if (time < drops || time > gone) return
    const { turn, sip } = drinkingCan(time)
    const share = (from: number, to: number) => Math.min(1, Math.max(0, (time - from) / (to - from)))
    const [falls, out, flies] = [share(drops, drops + 0.2) ** 2, share(taken, taken + 0.4), share(thrown, gone)]
    // From the machine into its flipper, and from there straight ahead into the bin.
    const far = OUTLET.ahead + (0.21 - sip * 0.02 - OUTLET.ahead) * out + (BIN.ahead - 0.21) * flies
    const up = OUTLET.up + 0.16 * (1 - falls) + (0.17 - OUTLET.up + sip * 0.08) * out + (BIN.up - 0.17) * flies
    const side = 0.04 * out * (1 - flies)
    const tip = -sip * 0.7 - flies * 6
    const [sin, cos] = [Math.sin(turn), Math.cos(turn)]
    const [x, y, z] = [side * cos + far * sin, up + 1.6 * flies * (1 - flies), far * cos - side * sin]
    bits.add("stick", RED, x, y, z, 0.075, 0.115, 0.075, tip, turn)
    bits.add("stick", STEEL, x, y, z, 0.06, 0.122, 0.06, tip, turn)
  },
  guide: addFlag,
  lead: (bits, tiles) => addFlag(bits, tiles * 2),
  hockey: (bits) => addStick(bits, 0),
  shoot: (bits, time) => addStick(bits, Math.max(0, 1 - time / 0.45)),
  celebrate(bits, time) {
    const up = 0.5 + Math.abs(Math.sin(time * 9)) * 0.09
    bits.add("stick", STICK, 0.3, up, 0.02, 0.032, 0.6, 0.032, 0, 0, 1.45)
    bits.add("box", PAPER, -0.32, up + 0.1, 0.02, 0.05, 0.13, 0.03)
  },
  peek(bits, _, { y }) {
    if (y > -0.02 || y + LID < HOLE_TOP) return // out on the pavement, or so deep that the cover is back in its place
    // The hole, just over the cover that lies there, and the cover on its head.
    bits.add("stick", HOLE, 0, 0.032 - y, 0, 0.76, 0.004, 0.76)
    bits.add("stick", IRON, 0, LID, 0, 0.76, 0.03, 0.76, 0.08)
    bits.add("stick", 0x4a4b45, 0, LID + 0.029, 0, 0.62, 0.006, 0.62, 0.08)
    bits.add("ball", 0x8d907f, 0, LID + 0.037, 0, 0.34, 0.012, 0.18, 0.08, 0.4)
  },
}

/** A book that lies open toward whoever reads it, so large, with a page so far over. */
function addBook(bits: Bits, color: number, turned: number, size: number) {
  // The far edge is higher than the near one, and the outer edges are higher than the spine.
  const [tipped, ahead] = [-0.75, 0.14 + size * 0.11]
  const add = (
    what: number,
    side: number,
    up: number,
    far: number,
    wide: number,
    thick: number,
    long: number,
    turn: number,
  ) => bits.add("box", what, side * size, up, far, wide * size, thick, long * size, tipped, 0, turn)
  for (const side of [-1, 1]) {
    add(color, side * 0.075, 0.2, ahead, 0.15, 0.012, 0.2, side * 0.25)
    add(PAPER, side * 0.072, 0.212, ahead - 0.008, 0.135, 0.012, 0.18, side * 0.25)
  }
  const turning = turned * Math.PI
  if (turned < 1) add(PAPER, Math.cos(turning) * 0.06, 0.262, ahead, 0.13, 0.006, 0.12, turning) // clear of the bill
}

/** Two wide sheets that somebody reads, so far before it. */
function addOpenNewspaper(bits: Bits, ahead: number) {
  const [up, tipped] = [0.25, -0.85]
  for (const side of [-1, 1]) {
    bits.add("box", PAPER, side * 0.1, up, ahead, 0.2, 0.01, 0.25, tipped, 0, side * 0.2)
    // The back of it, which others see.
    bits.add("box", STEEL, side * 0.1, up + 0.046, ahead + 0.054, 0.15, 0.018, 0.05, tipped, 0, side * 0.2)
    for (const k of [0, 1])
      bits.add(
        "box",
        IRON,
        side * 0.1,
        up - 0.014 - k * 0.037,
        ahead - 0.002 - k * 0.032,
        0.15,
        0.016,
        0.012,
        tipped,
        0,
        side * 0.2,
      )
  }
}

/** Where somebody holds a folded newspaper. */
export const NEWS_IN_FLIPPERS = { ahead: 0.31, up: 0.17 }
/** Adds so many newspapers, one on the other, the title of each at its far end. They lie a little crooked. */
export function addNewspapers(bits: Bits, { side = 0, up, ahead, turn = 0 }: Offset, count = 1) {
  for (let k = 0; k < count; k++) {
    const crooked = turn + (count > 1 ? Math.sin(k * 2.4) * 0.12 : 0)
    bits.add("box", PAPER, side, up + (k + 0.5) * NEWSPAPER, ahead, 0.27, NEWSPAPER * 0.8, 0.33, 0, crooked)
    if (k < count - 1) continue
    const [sin, cos, top] = [Math.sin(crooked), Math.cos(crooked), up + count * NEWSPAPER]
    const print = (color: number, left: number, far: number, wide: number, long: number, thick = 0.004) =>
      bits.add(
        "box",
        color,
        side + left * cos + far * sin,
        top,
        ahead + far * cos - left * sin,
        wide,
        thick,
        long,
        0,
        crooked,
      )
    // Its name, with gaps between the letters, a picture, and lines beside and below that.
    print(HOLE, 0, 0.12, 0.22, 0.04)
    for (const gap of [-0.07, -0.035, 0.012, 0.05]) print(PAPER, gap, 0.12, 0.008, 0.042, 0.006)
    print(STEEL, 0.05, 0.02, 0.12, 0.11)
    print(IRON, 0.05, -0.012, 0.12, 0.045, 0.006)
    for (const line of [0.066, 0.036, 0.006, -0.024]) print(IRON, -0.065, line, 0.08, 0.012)
    for (const line of [-0.065, -0.095, -0.125]) print(IRON, 0, line, 0.22, 0.012)
  }
}

/** Where an editor holds a page, how tall that is, and how high up it crumples it up. */
const PAGE = { ahead: 0.25, up: 0.29, tall: 0.15 }
const CRUMPLED = 0.33
/** Where the page comes out of the typewriter and where the basket is, seen from its chair, as in blender/rooms/bookRoom.py. */
const TYPEWRITER = { ahead: 0.45, up: 0.35 }
const BASKET = { side: -0.98, ahead: 0.37, up: -0.08 }

/** Adds a page with so many lines on it, which can be seen from both sides. */
function addPage(bits: Bits, side: number, up: number, ahead: number, tip: number, tall: number, lines: number) {
  bits.add("box", PAPER, side, up, ahead, 0.15, tall, 0.006, tip)
  for (let k = 0; k < lines; k++) {
    const down = tall / 2 - 0.018 - k * 0.015
    bits.add(
      "box",
      IRON,
      side + (k % 3) * 0.006,
      up + down * Math.cos(tip),
      ahead + down * Math.sin(tip),
      0.11 - (k % 3) * 0.012,
      0.005,
      0.01,
      tip,
    )
  }
}

/** Adds the page that an editor has typed, tipped toward it. */
export function addTypedPage(bits: Bits, place: Place) {
  addPage(bits.from(place), 0, 0, 0, -0.75, PAGE.tall, TYPING.lines)
}
export const PAGE_IN_FLIPPERS = { ahead: PAGE.ahead, up: PAGE.up }

/** Adds what somebody has got at the news desk, folded, or open before it while it reads. */
export function addNewspaper(bits: Bits, place: Place, at: Offset, isOpen: boolean) {
  bits.from(place)
  if (isOpen) addOpenNewspaper(bits, 0.25)
  else addNewspapers(bits, at)
}

/**
 * Where the drinks machine of the Dance Lounge lets cans out, seen from whoever is before it, and the bin, once it has
 * turned to that, as in blender/rooms/danceLounge.py.
 */
const OUTLET = { ahead: 0.33, up: 0.213 }
const BIN = { ahead: 1.09, up: 0.24 }

function addBurger(bits: Bits, up: number, ahead: number, size: number) {
  bits.add("ball", BUN, 0, up, ahead, 0.13 * size, 0.05 * size)
  bits.add("stick", MEAT, 0, up + 0.012 * size, ahead, 0.13 * size, 0.022 * size)
  bits.add("stick", LETTUCE, 0, up + 0.034 * size, ahead, 0.145 * size, 0.01 * size)
  bits.add("ball", BUN, 0, up + 0.045 * size, ahead, 0.13 * size, 0.09 * size)
}

/** Adds a tray with something to drink, and with a burger on it as long as nobody has that in its flippers. */
export function addTray(bits: Bits, place: Place, { ahead, up }: Offset, hasBurger: boolean) {
  bits.from(place)
  bits.add("box", RED, 0, up + 0.01, ahead, 0.27, 0.016, 0.19)
  bits.add("stick", PAPER, -0.085, up + 0.018, ahead + 0.03, 0.055, 0.09)
  bits.add("stick", WAVE, -0.085, up + 0.1, ahead + 0.03, 0.012, 0.05)
  if (hasBurger) addBurger(bits, up + 0.035, ahead, 1)
}

/** How high the counters of the Coffee Shop are over the feet of whoever works behind them, and where the blender stands on
 * the one with fruit, how wide and tall it is and how high its top is, as in blender/rooms/coffeeShop.py. */
const COUNTER = 0.295
const BLENDER = { side: 0.31, ahead: 0.48, up: 0.39, wide: 0.31, tall: 0.37, top: 0.9 }
/** Where a cup stands in the machine behind the barista, where the clean ones are, and where the full ones go, side by side. */
const MACHINE = { ahead: 0.46, up: 0.342 }
const CLEAN = { side: 0.155, ahead: 0.44 }
const CARRIED = { ahead: 0.28, up: 0.3 }
const ROW = { ahead: 0.5, side: -0.06, apart: 0.13 }
const [MUG, COFFEE] = [0x6fc0ae, 0x5b3a22]

/** A glass with a straw, filled so far, 0 to 1. */
function addGlass(bits: Bits, side: number, up: number, ahead: number, tip: number, color: number, full: number) {
  bits.add("stick", DROP, side, up, ahead, 0.075, 0.13, 0.075, tip)
  if (full > 0) bits.add("stick", color, side, up + 0.008, ahead, 0.083, 0.11 * full, 0.083, tip)
  bits.add("stick", RED, side + 0.012, up + 0.05, ahead, 0.012, 0.15, 0.012, tip, 0, -0.15)
}

function addMug(bits: Bits, side: number, up: number, ahead: number, isFull: boolean) {
  bits.add("stick", MUG, side, up, ahead, 0.085, 0.08, 0.085)
  if (isFull) bits.add("stick", COFFEE, side, up + 0.076, ahead, 0.07, 0.008, 0.07)
  bits.add("box", MUG, side + 0.05, up + 0.042, ahead, 0.04, 0.042, 0.015)
}

/** The cloth with which a counter is wiped, to and fro around so far to the left. */
function addCloth(bits: Bits, idle: number, middle: number) {
  const { busy, side } = wiping(idle)
  if (busy === 1) bits.add("box", PAPER, middle + side, COUNTER + 0.008, 0.36, 0.1, 0.016, 0.07, 0, side * 2)
}

/** Puffs that rise and get smaller. */
function addSteam(bits: Bits, time: number, side: number, up: number, ahead: number, size: number) {
  for (const k of [0, 1, 2]) {
    const t = (time * 0.7 + k / 3) % 1
    bits.add("ball", FOAM, side + Math.sin(t * 7 + k) * size * 0.3, up + t * size * 4.5, ahead, size * (1 - t * 0.8))
  }
}

/** Adds a pizza with its middle there, as large as those that are eaten: how much sauce and cheese is on it, how many slices of sausage, and
 * how far it is baked, 0 to 1. */
export function addWholePizza(
  bits: Bits,
  { side = 0, up, ahead }: Offset,
  sauce = 1,
  cheese = 1,
  sausage = 7,
  baked = 1,
) {
  for (const [color, over, wide, high] of [
    [paint.lerpColors(RAW, BAKED, baked).getHex(), 0.008, 0.29, 0.016],
    [RED, 0.018, 0.25 * sauce, 0.004],
    [CHEESE, 0.022, 0.23 * cheese, 0.004],
  ] as const)
    if (wide > 0) bits.add("disc", color, side, up + over, ahead, wide, wide, high, Math.PI / 2)
  for (let k = 0; k < sausage; k++) {
    const far = k === 0 ? 0 : 0.078
    bits.add(
      "stick",
      SAUSAGE,
      side + Math.sin(k * 1.047) * far,
      up + 0.024,
      ahead + Math.cos(k * 1.047) * far,
      0.042,
      0.004,
      0.042,
    )
  }
}

/** Where a cook's things are, seen from it: the bowl with dough, the pot of sauce, the pizza on the peel over the counter, as it turns
 * with that, and in the oven. As in blender/rooms/pizzaParlor.py. */
const BOWL = { side: -0.543, ahead: 0.45, up: 0.36 }
const POT = { side: -0.31, ahead: 0.543, up: 0.33 }
const PEEL = { up: 0.302, ahead: 0.5, turning: 0.42, in: 1.02, long: 0.8, wood: 0xc79a5c }

/** Adds what a cook makes a pizza with, how that comes about, and those that are ready. */
export function addCooking(bits: Bits, place: Place, time: number, pizzas: number) {
  const { kneads, tosses, sauces, tops, bakes, has, slides, served } = COOKING
  bits.from(place)
  const isMaking = time < served
  for (let k = 0; k < pizzas - Number(isMaking); k++) addWholePizza(bits, READY[k]!)
  const { turn, reach, up } = baking(time)
  const [sin, cos] = [Math.sin(turn), Math.cos(turn)]
  const far = PEEL.ahead + (PEEL.turning - PEEL.ahead) * between(up + reach, 0, 0.5)
  const middle = far + (PEEL.in - far) * reach
  /** So far ahead of the cook as it is turned now, and so far to its left. */
  const at = (ahead: number, side = 0) => ({ side: sin * ahead + cos * side, ahead: cos * ahead - sin * side })
  const high = PEEL.up + up * 0.1 + reach * 0.02
  const blade = at(middle)
  const handle = at(middle - PEEL.long, -0.2 * (1 - reach * 0.4))
  bits.add("box", PEEL.wood, blade.side, high, blade.ahead, 0.3, 0.014, 0.3, 0, turn)
  const [dx, dz] = [blade.side - handle.side, blade.ahead - handle.ahead]
  bits.add(
    "stick",
    PEEL.wood,
    handle.side,
    high,
    handle.ahead,
    0.026,
    Math.hypot(dx, dz) - 0.12,
    0.026,
    Math.PI / 2,
    Math.atan2(dx, dz),
  )

  // The ladle stands in its pot but for spreading the sauce in rounds that get wider.
  const sauce = between(time, sauces + 0.6, tops - 0.6)
  const spreads = between(time, sauces, sauces + 0.6) - between(time, tops - 0.6, tops)
  const [round, wide] = [sauce * Math.PI * 7, 0.105 * sauce]
  const mix = (from: number, to: number) => from + (to - from) * spreads
  const ladle = {
    side: mix(POT.side, Math.sin(round) * wide),
    ahead: mix(POT.ahead, PEEL.ahead + Math.cos(round) * wide),
    up: mix(POT.up, high + 0.03) + spreads * (1 - spreads) * 0.5,
  }
  bits.add("ball", STEEL, ladle.side, ladle.up, ladle.ahead, 0.06, 0.035, 0.06)
  bits.add("stick", STEEL, ladle.side, ladle.up, ladle.ahead, 0.014, 0.2, 0.014, -0.55, -0.4)
  if (!isMaking) return

  if (time < sauces) {
    // A ball out of the bowl, pressed flat, and tossed.
    const taken = between(time, 0.4, kneads)
    const flat = between(time, kneads, tosses)
    const t = time > tosses ? ((time - tosses) % TOSS) / TOSS : 0
    const thrown = 4 * t * (1 - t)
    const wider = 0.12 + flat * 0.13 + thrown * 0.05 + between(time, tosses, sauces) * 0.04
    const [side, ahead] = [BOWL.side * (1 - taken), BOWL.ahead + (PEEL.ahead - BOWL.ahead) * taken - thrown * 0.16]
    const over = high + 0.05 - flat * 0.036
    const lies = BOWL.up + (over - BOWL.up) * taken + 0.6 * taken * (1 - taken) + thrown * 0.7
    if (flat < 1) bits.add("ball", DOUGH, side, lies, ahead, wider, 0.1 - flat * 0.075, wider)
    else
      bits.add(
        "disc",
        DOUGH,
        side,
        lies + 0.009,
        ahead,
        wider,
        wider,
        0.018,
        Math.PI / 2 + Math.sin(t * Math.PI * 2) * 0.35,
      )
    return
  }
  // On the peel, but for the time that it lies in the oven without that, and in the end slid off to where it is ready.
  const alone = at(PEEL.in)
  const slid = between(time, slides, served)
  const ready = READY[pizzas - 1]!
  const isIn = time > bakes && time < has
  const [from, bed] = isIn ? [alone, PEEL.up + 0.027] : [blade, high + 0.007]
  const lies = {
    side: from.side + (ready.side - from.side) * slid,
    ahead: from.ahead + (ready.ahead - from.ahead) * slid,
    up: bed + (ready.up - bed) * slid,
  }
  const falls = Array.from({ length: 7 }, (_, k) => between(time, tops + 0.9 + k * 0.17, tops + 1.25 + k * 0.17))
  const landed = falls.filter((share) => share === 1).length
  addWholePizza(bits, lies, sauce, between(time, tops, tops + 1), landed, between(time, bakes, has))
  // Cheese and sausage that fall onto it.
  for (const [k, share] of falls.entries())
    if (share > 0 && share < 1)
      bits.add(
        "stick",
        SAUSAGE,
        (k ? Math.sin(k * 1.047) : 0) * 0.078,
        high + 0.03 + (1 - share) * 0.16,
        PEEL.ahead + (k ? Math.cos(k * 1.047) : 0) * 0.078,
        0.042,
        0.004,
      )
  if (time > tops && time < tops + 1.1)
    for (let k = 0; k < 9; k++) {
      const share = (time * 2.2 + k / 9) % 1
      bits.add(
        "box",
        CHEESE,
        Math.sin(k * 2.4) * 0.09,
        high + 0.03 + (1 - share) * 0.15,
        PEEL.ahead + Math.cos(k * 2.4) * 0.09,
        0.012,
        0.012,
        0.022,
        0,
        k,
      )
    }
}

/** Adds the coffees before a barista, and the one it is making, which it takes to the machine behind it and back. */
export function addCups(bits: Bits, place: Place, time: number, cups: number) {
  bits.from(place)
  const isMaking = time < BREW.ready
  for (let k = 0; k < cups - Number(isMaking); k++) {
    addMug(bits, ROW.side - k * ROW.apart, COUNTER, ROW.ahead, true)
    addSteam(bits, time + k * 0.4, ROW.side - k * ROW.apart, COUNTER + 0.1, ROW.ahead, 0.022)
  }
  addCloth(bits, time - BREW.ends, 0)
  if (!isMaking || time < 0.4) return
  const { turn, atMachine, atCounter, isRunning } = brewing(time)
  const taken = Math.min(1, (time - 0.4) / 0.5)
  const far =
    CARRIED.ahead +
    (1 - taken) * (CLEAN.ahead - CARRIED.ahead) +
    atMachine * (MACHINE.ahead - CARRIED.ahead) +
    atCounter * (ROW.ahead - CARRIED.ahead)
  const aside = (1 - taken) * CLEAN.side + atCounter * (ROW.side - (cups - 1) * ROW.apart)
  const [side, ahead] = [Math.sin(turn) * far + aside, Math.cos(turn) * far]
  const up = CARRIED.up + atMachine * (MACHINE.up - CARRIED.up) - atCounter * (CARRIED.up - COUNTER)
  addMug(bits, side, up, ahead, time > BREW.pours + 1)
  if (isRunning) bits.add("stick", COFFEE, side, up + 0.04, ahead, 0.016, 0.14)
  if (atMachine > 0.5) addSteam(bits, time, side, up + 0.1, ahead * 0.78, 0.09)
  else if (time > BREW.pours) addSteam(bits, time, side, up + 0.1, ahead, 0.03)
}

/** Adds a round tray, with a coffee on it or none. */
export function addCoffeeTray(bits: Bits, place: Place, { ahead, up }: Offset, hasCoffee: boolean, time: number) {
  bits.from(place)
  bits.add("stick", WOOD, 0, up, ahead, 0.25, 0.014)
  bits.add("stick", PAPER, -0.07, up + 0.014, ahead - 0.03, 0.045, 0.05) // milk
  if (!hasCoffee) return
  addMug(bits, 0.035, up + 0.014, ahead + 0.02, true)
  addSteam(bits, time, 0.035, up + 0.11, ahead + 0.02, 0.022)
}

/** Adds a tower of parcels, which sways more the higher up while they are carried, or which stands on the floor. */
export function addParcels(bits: Bits, place: Place, time: number | undefined) {
  bits.from(place)
  let up = time === undefined ? -BENCH : 0.14
  for (const [k, { color, size }] of PARCELS.entries()) {
    const sway = time === undefined ? 0 : Math.sin(time * 5 - k * 0.5) * 0.009 * k * k
    const [side, ahead] = time === undefined ? [0.2, 0.34] : [sway, 0.29]
    const turn = Math.sin(k * 2.4) * 0.25
    bits.add("box", color, side, up + size * 0.35, ahead, size, size * 0.7, size, 0, turn, -sway * 2)
    bits.add("box", PAPER, side, up + size * 0.35, ahead, size * 0.18, size * 0.72, size * 1.02, 0, turn, -sway * 2)
    up += size * 0.7
  }
}

/** Adds a balloon on a string, which sways over whoever holds it. The string is short enough for the door of the Mall. */
export function addBalloon(bits: Bits, place: Place, time: number) {
  const lean = Math.sin(time * 1.4) * 0.09
  bits.from(place)
  bits.add("stick", PAPER, 0.2, 0.2, 0.08, 0.01, 0.37, 0.01, 0, 0, -lean)
  bits.add("ball", RED, 0.2 + Math.sin(lean) * 0.5, 0.2 + Math.cos(lean) * 0.5, 0.08, 0.27, 0.32)
}

/** Adds the ball that pets fetch. */
export function addBall(bits: Bits, place: Place, { ahead, up, side = 0 }: Offset) {
  bits.from(place).add("ball", TENNIS, side, up, ahead, 2 * BALL.radius)
}

/** Adds a brush in the left flipper, which goes to and fro with that while a pet is brushed: a low one, or one high up. */
export function addBrush(bits: Bits, place: Place, time: number | undefined, isHigh = false) {
  const stroke = time === undefined ? 0 : stroking(time)
  let [up, ahead] = [0.17, 0.16]
  // Pets high up sit at two heights, and this is on either.
  if (time !== undefined)
    [up, ahead] = isHigh ? [0.365 + stroke * 0.07, 0.33] : [0.15 + stroke * 0.05, 0.33 + stroke * 0.05]
  bits.from(place)
  bits.add("box", RED, 0.11, up, ahead, 0.05, 0.03, 0.17)
  bits.add("box", PAPER, 0.11, up - 0.025, ahead + 0.03, 0.045, 0.03, 0.1)
}

/** Adds a note of the Phone Office, somewhere in the room. */
export function addNote(bits: Bits, place: Place) {
  bits.from(place).add("box", PAPER, 0, 0, 0, 0.14, 0.01, 0.18)
}

/** Adds the flag that a guide holds up. */
function addFlag(bits: Bits, time: number) {
  const wave = Math.sin(time * 6) * 0.12
  bits.add("stick", WOOD, 0.22, 0.3, 0, 0.022, 0.42, 0.022)
  bits.add("box", RED, 0.32, 0.64, 0, 0.2, 0.13, 0.012, 0, wave)
}

/** Adds a hockey stick that rests on the ice, or that is `raised` in front after a shot. */
function addStick(bits: Bits, raised: number) {
  const [ahead, up] = [BLADE.ahead + raised * 0.12, 0.025 + raised * 0.2]
  // From its blade up across the body to the far flipper.
  bits.add("stick", STICK, BLADE.side, up, ahead, 0.032, 0.5, 0.032, -0.5 - raised * 0.45, 0, -0.55)
  bits.add("box", STICK, BLADE.side - 0.045, up, ahead, 0.13, 0.05, 0.025)
  bits.add("box", PAPER, BLADE.side - 0.055, up, ahead, 0.07, 0.056, 0.031)
}

/** Adds the puck on the ice. */
export function addPuck(bits: Bits, { x, y, z }: Point3) {
  bits.from({ x, y, z, heading: 0 }).add("stick", HOLE, 0, 0.004, 0, 0.115, 0.036, 0.115)
}

/** Adds what goes with a pose, for a penguin that has held it for `time` seconds. Hats go on its `head`. */
export function addHeld(
  bits: Bits,
  pose: Pose,
  time: number,
  place: Place,
  color?: number,
  water = SEA_LEVEL,
  head = place,
) {
  HELD[pose]?.(bits.from(place), time, place, color, water, head)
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

/** Adds two drumsticks, which come down in turn in time with the music. */
export function addDrumsticks(bits: Bits, drummer: Place, time: number) {
  bits.from(drummer)
  for (const { ahead, side = 0, up } of maracasAt(time))
    bits.add("stick", 0xd9b98a, side, up, ahead, 0.014, 0.19, 0.014, 1.25)
}

/** Adds a jet pack: two tanks of steel with golden caps, on the back of whoever is there, or of nobody. With a belt it is worn, and
 * with a time flames come out below. */
export function addJetpack(bits: Bits, place: Place, isWorn = false, time?: number) {
  bits.from(place)
  bits.add("box", 0x7a5230, 0, 0.26, -0.21, 0.09, 0.16, 0.1)
  for (const side of [-0.095, 0.095]) {
    bits.add("stick", 0x7f9bb0, side, 0.13, -0.28, 0.17, 0.27)
    for (const up of [0.17, 0.34]) bits.add("stick", IRON, side, up, -0.28, 0.177, 0.03)
    bits.add("ball", 0xf0c02e, side, 0.4, -0.28, 0.165, 0.2)
    bits.add("cone", HOLE, side, 0.075, -0.28, 0.14, 0.12)
    if (time === undefined) continue
    const long = 0.28 + Math.sin(time * 31 + side * 40) * 0.06
    bits.add("cone", FLAME, side, 0.09, -0.28, 0.13, long, 0.13, Math.PI)
    bits.add("cone", GLOW, side, 0.09, -0.28, 0.08, long * 0.6, 0.08, Math.PI)
  }
  if (!isWorn) return
  bits.add("stick", 0x7a5230, 0, 0.17, 0, 0.39, 0.03, 0.385)
  bits.add("box", GLOW, 0, 0.185, 0.195, 0.06, 0.045, 0.02)
}

/** Adds a jackhammer that shakes in front of a penguin, down on the rock. */
export function addJackhammer(bits: Bits, place: Place, time: number) {
  const up = Math.abs(Math.sin(time * 22)) * 0.025
  bits.from(place)
  bits.add("stick", STEEL, 0, up, 0.24, 0.03, 0.14, 0.03)
  bits.add("box", 0xf2d21f, 0, 0.21 + up, 0.24, 0.1, 0.16, 0.1)
  bits.add("box", HOLE, 0, 0.3 + up, 0.24, 0.26, 0.03, 0.035)
}

/** Three pieces of amber in a lump of rock. */
export function addAmber(bits: Bits, place: Place) {
  bits.from(place).add("ball", 0x64799b, 0, 0, 0, 0.17, 0.1, 0.14)
  bits.add("box", 0xf0a02e, 0, 0.055, 0, 0.09, 0.07, 0.07, 0.3, 0.5, 0.2)
  bits.add("box", 0xffd070, -0.055, 0.035, 0.015, 0.055, 0.05, 0.05, 0.2, 0.2, 0.7)
  bits.add("box", 0xd98a26, 0.055, 0.035, 0.01, 0.06, 0.045, 0.05, -0.2, 0.8, -0.5)
}

export function addSurfboard(bits: Bits, place: Place) {
  bits.from(place).add("ball", 0xf2c43a, 0, 0.03, 0, 0.3, 0.06, 0.8)
}

/** A golden trolley before whoever pushes it, with luggage on it or none. */
export function addTrolley(bits: Bits, place: Place, isLoaded: boolean) {
  bits.from(place)
  bits.add("box", BRASS, 0, 0.09, 0.48, 0.34, 0.03, 0.46)
  for (const side of [-0.13, 0.13]) for (const ahead of [0.31, 0.65]) bits.add("ball", HOLE, side, 0.04, ahead, 0.07)
  for (const ahead of [0.27, 0.69]) bits.add("stick", BRASS, 0, 0.09, ahead, 0.028, 0.6)
  bits.add("box", BRASS, 0, 0.7, 0.48, 0.03, 0.03, 0.45)
  if (!isLoaded) return
  bits.add("box", 0xa8562e, 0, 0.21, 0.47, 0.27, 0.2, 0.33)
  bits.add("box", 0x3f6f8a, 0.01, 0.37, 0.48, 0.22, 0.13, 0.26, 0, 0.2)
  bits.add("box", 0x8a5ac0, -0.02, 0.47, 0.47, 0.17, 0.08, 0.2, 0, -0.25)
}

/** The boards for four in a row, `four_table` in blender/gear.py, enlarged: how far before those who play the middle is, how high over
 * their seats the lowest discs are, and how far apart they all are. */
const DISCS = { ahead: 0.558, up: 0.333, apart: 0.085, wide: 0.066 }

/** The discs that somebody has dropped into the board before it. They go right through that, so both sides show them. */
export function addDiscs(bits: Bits, place: Place, discs: readonly Disc[], color: number) {
  bits.from(place)
  for (const { column, up, reached } of discs) {
    const ahead = DISCS.ahead + (column - (BOARD.columns - 1) / 2) * DISCS.apart
    const high = DISCS.up + up * DISCS.apart
    const [from, along] = [{ ahead: 0.26, up: 0.3, side: 0.14 }, 1 - reached]
    bits.add(
      "disc",
      color,
      from.side * along,
      high + (from.up - high) * along + reached * along * 0.3,
      ahead + (from.ahead - ahead) * along,
      DISCS.wide,
      DISCS.wide,
      0.074,
      0,
      Math.PI / 2,
    )
  }
}

/** A fish on a line, which hangs from the tip of a penguin's left flipper and wriggles. */
export function addCatch(bits: Bits, place: Place, time: number, color: number) {
  bits.from(place)
  const [side, tip, swing] = [0.26, 0.53, Math.sin(time * 2.6) * 0.015]
  const flap = Math.sin(time * 17) * 0.3 * Math.max(0, Math.sin(time * 1.9))
  bits.add("stick", PAPER, side, tip - 0.2, 0.02, 0.012, 0.2, 0.012)
  bits.add("ball", color, side + swing, tip - 0.32, 0.02, 0.16, 0.25, 0.08, 0, flap)
  bits.add("ball", PAPER, side + swing + 0.03, tip - 0.26, 0.055, 0.035)
  bits.add("cone", color, side + swing, tip - 0.505, 0.02, 0.17, 0.1, 0.04, 0, flap)
}
