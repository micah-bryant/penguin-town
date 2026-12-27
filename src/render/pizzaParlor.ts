import type { Cast } from "../sim/cast"
import { addWholePizza, type Bits } from "./held"
import { type Door, ENLARGED, onDoor, openFor, piecesOf } from "./roomParts"

// What moves in the Pizza Parlor, as in blender/rooms/pizzaParlor.py: its front doors, those of the kitchen, and the conveyor. The cook's
// things are in held.ts, and the embers of the second oven in moving.ts.

/** The two leaves of the front doors up their steps. They open into the room. */
const FRONT_DOORS = ([-1, 1] as const).map((side): Door => ({
  x: 0.15 + side * 0.225,
  y: 0.142,
  z: -2.24,
  heading: 0,
  wide: 0.45,
  high: 1.015,
  hinge: side,
  turns: side * -1.5,
}))
/** The same as OPENED for them, so that they are closed while somebody is still out of sight behind them. */
const PUSHED = { near: 0.9, far: 1.25 }
const [OAK, OAK_LIGHT, OAK_DARK] = [0xa86a22, 0xc98a36, 0x7a4a14]
const [GLASS, SHINE, STEEL, STEEL_DARK] = [0xb2d6e4, 0xe6f6fb, 0xb4b8be, 0x7d8189]

/** Of wood with a tall pane, two slanted steel bars to push across it, and a plate below, for whoever comes or goes. */
export function frontDoors(bits: Bits, all: Cast["all"]) {
  const at = piecesOf(bits)
  for (const door of FRONT_DOORS) {
    onDoor(bits, door, openFor(all, door, PUSHED))
    const { wide, high, hinge } = door
    at(0, high / 2, wide + 0.001, high, 0.04, OAK) // a little into the other one, or light shows between them
    at(0, high / 2, wide - 0.05, high - 0.05, 0.05, OAK_LIGHT)
    at(0, high * 0.56, wide - 0.12, high * 0.76, 0.054, OAK_DARK)
    at(0, high * 0.56, wide - 0.15, high * 0.73, 0.058, GLASS, "light")
    for (const [side, w] of [
      [-0.05, 0.05],
      [0.03, 0.02],
    ] as const)
      slanted(bits, "light", SHINE, side, high * 0.68, w, 0.3, 0.061, -0.4)
    at(0, 0.09, wide - 0.1, 0.11, 0.06, STEEL)
    // Higher toward the hinge, so that both make a wide V.
    for (const up of [0.47, 0.35]) {
      slanted(bits, "box", STEEL, 0, up, 0.055, wide - 0.05, 0.1, hinge * (Math.PI / 2 + 0.42))
      slanted(bits, "box", STEEL_DARK, 0, up - 0.032, 0.012, wide - 0.05, 0.096, hinge * (Math.PI / 2 + 0.42))
    }
  }
}

/** Adds a piece of a door that is tipped to its right. */
function slanted(
  bits: Bits,
  form: "box" | "light",
  color: number,
  side: number,
  up: number,
  wide: number,
  tall: number,
  deep: number,
  tip: number,
) {
  const [w, h, d] = [wide * ENLARGED, tall * ENLARGED, deep * ENLARGED]
  bits.add(form, color, side * ENLARGED, up * ENLARGED, 0, w, h, d, 0, 0, tip)
}

/** The two leaves of the kitchen's doors, which swing both ways. */
const SWING_DOORS = ([-1, 1] as const).map((side): Door => ({
  x: -2 + side * 0.205,
  y: 0.13,
  z: -2.24,
  heading: 0,
  wide: 0.41,
  high: 0.68,
  hinge: side,
  turns: side * 1.45,
}))
const KITCHEN = { x: -2, y: 0, z: -2.24 }
/** The waiter stops farther behind them than that. */
const SWUNG = { near: 0.5, far: 0.9 }
/** The planks of a leaf, from its hinge to its edge: how high each begins and ends, and its color. */
const PLANKS = [
  { from: 0.04, to: 0.6, color: 0xa87030 },
  { from: 0, to: 0.63, color: 0xb97c38 },
  { from: 0, to: 0.68, color: 0xc4873f },
  { from: 0, to: 0.68, color: 0xb87a34 },
]
const [IRON, IRON_LIGHT] = [0x7c6424, 0xa98c3c]

const isGoingIn = ({ fromZ, toZ }: Cast["all"][number]) => toZ < fromZ

/** Of wooden planks with large iron hinges. They swing away from whoever comes. */
export function swingDoors(bits: Bits, all: Cast["all"]) {
  const at = piecesOf(bits)
  const [inward, outward] = [all.filter(isGoingIn), all.filter((each) => !isGoingIn(each))]
  const open = openFor(inward, KITCHEN, SWUNG) - openFor(outward, KITCHEN, SWUNG)
  for (const door of SWING_DOORS) {
    onDoor(bits, door, open)
    const { wide, hinge } = door
    const plank = wide / PLANKS.length
    for (const [k, { from, to, color }] of PLANKS.entries()) {
      const side = hinge * (wide / 2 - (k + 0.5) * plank)
      at(side, (from + to) / 2, plank - 0.006, to - from, 0.035, color)
      at(side + 0.02, (from + to) / 2, 0.004, (to - from) * 0.7, 0.037, 0x8a5a24)
      at(side - 0.018, (from + to) / 2 + 0.05, 0.004, (to - from) * 0.5, 0.037, 0x8a5a24)
    }
    at(hinge * 0.01, 0.31, wide - 0.03, 0.6, 0.02, OAK_DARK)
    // A band from the hinge, which ends in two horns.
    at(hinge * (wide / 2 - 0.012), 0.33, 0.03, 0.22, 0.056, IRON)
    at(hinge * 0.1, 0.33, 0.2, 0.09, 0.046, IRON)
    for (const [side, up, w, h] of [
      [-0.02, 0.33, 0.1, 0.16],
      [-0.035, 0.42, 0.085, 0.06],
      [-0.035, 0.24, 0.085, 0.06],
    ] as const)
      at(hinge * side, up, w, h, 0.046, IRON, "disc")
    for (const side of [0.13, 0.05]) at(hinge * side, 0.33, 0.032, 0.032, 0.054, IRON_LIGHT, "disc")
  }
}

/** The conveyor: its middle, its top, where it comes out of the kitchen's far wall and ends in the oven, how wide it is and how fast. */
const BELT = { x: -2.86, y: 0.421, from: -3.2, to: -0.6, wide: 0.24, speed: 0.11 }
/** How far apart the seams of the belt are, and the pizzas on it. */
const [SEAMS, APART] = [0.17, 0.51]

/** Pizzas that still have to be baked, on a belt that moves on and on. */
export function conveyor(bits: Bits, time: number) {
  const { x, y, from, to, wide, speed } = BELT
  const gone = time * speed
  bits.from({ x: x * ENLARGED, y: y * ENLARGED, z: from * ENLARGED, heading: 0 })
  for (let far = gone % SEAMS; far < to - from; far += SEAMS)
    bits.add("box", 0x767472, 0, 0.002, far * ENLARGED, wide * ENLARGED, 0.004, 0.014)
  for (let far = gone % APART; far < to - from; far += APART)
    addWholePizza(bits, { side: 0, up: 0.012, ahead: far * ENLARGED }, 1, 1, 7, 0.25)
}
