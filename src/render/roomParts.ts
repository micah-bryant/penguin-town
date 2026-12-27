import * as THREE from "three"
import { type Cast, currentStep, type Walker } from "../sim/cast"
import { ESCALATOR, stepsAt } from "../sim/escalator"
import { doorAt } from "../sim/fishing"
import { BASKETBALL, basketballAt, gameOf, ON_THE_FLOOR } from "../sim/hoops"
import { BAR, HEIGHTS } from "../sim/limbo"
import { curtainAt } from "../sim/play"
import { type Match, scoreOf, TARGETS, targetsAt, timeLeft } from "../sim/lounge"
import type { Point3 } from "../sim/plan"
import type { RoomName } from "../sim/rooms"
import { type Pieces, setLamp } from "./assets"
import { between, CALL, LID, REACH } from "../sim/pose"
import { NEWSPAPER, type Press } from "../sim/press"
import type { Visitors } from "../sim/visitors"
import { boilerParts } from "./boilerRoom"
import { commandLift } from "./commandRoom"
import { launchPad, moveBeacon } from "./beacon"
import { crackLight, moveDojo } from "./dojo"
import { moveAttic } from "./attic"
import { moveHotel } from "./hotel"
import { moveRooftop, rooftopParts } from "./rooftop"
import { moveMineShack } from "./mineShack"
import { moveSchool } from "./school"
import { moveSpa, spaParts } from "./spa"
import { moveSurfShop } from "./surfShop"
import { addNewspapers, type Bits, type Form, NEWS_IN_FLIPPERS } from "./held"
import { calling, onThePhone } from "./poses"
import { tileColor } from "./moving"
import { conveyor, frontDoors, swingDoors } from "./pizzaParlor"
import type { PropLayer } from "./props"
import type { Place } from "./penguins"

/** Those in a room and the pets that live there, the match in the Dance Lounge, the newspapers of the Book Room, the limbo in the Surf
 * Shop, and the lift of the Command Room. */
type Inside = Pick<Visitors, "all" | "lounge"> & Partial<Pick<Visitors, "press" | "residents" | "limbo" | "shaft">>

/** How much rooms are enlarged after they are built: ROOM_SCALE in blender/build_all.py. */
export const ENLARGED = 1.55
/** The Night Club's floor: how many tiles across and deep, the middle of the first, and how far apart they are, as in blender/rooms/nightClub.py. */
const FLOOR = { across: 6, deep: 4, x: -1.475, z: 1.55, apartX: 0.53, apartZ: 0.513, y: 0.057 }
/** How large each light is: a little more than the tile it covers, on all sides. */
const WIDE = { x: 0.484 * ENLARGED, y: 0.014 * ENLARGED, z: 0.469 * ENLARGED }
/** TILES there, so that the corners match. */
const TILE_COLORS = [0xe432d4, 0xf08a1e, 0xffee2e, 0xb8f82a, 0xdc1410] as const
/** The same around the lamp under each tile, and right over it. */
const PALER = [
  [0xf02cf0, 0xff28ff],
  [0xfa941c, 0xffa61e],
  [0xfff63a, 0xffff5c],
  [0xccfa34, 0xdcff3c],
  [0xf00c0a, 0xff0404],
] as const

type Point = [x: number, y: number, z: number]

/** Lights up the floor in time with the dancers. On each beat every tile changes, and the stripes of color move on over it. */
function danceFloor(lights: Bits, time: number) {
  for (let i = 0; i < FLOOR.across; i++)
    for (let k = 0; k < FLOOR.deep; k++) {
      const color = tileColor(i, k, time)
      const [x, y, z] = [FLOOR.x + i * FLOOR.apartX, FLOOR.y, FLOOR.z - k * FLOOR.apartZ].map(
        (at) => at * ENLARGED,
      ) as Point
      // Which way the middle of the floor is from a cut corner, or 0.
      const isCorner = (i === 0 || i === FLOOR.across - 1) && (k === 0 || k === FLOOR.deep - 1)
      const [right, ahead] = isCorner ? [i === 0 ? 1 : -1, k === 0 ? -1 : 1] : [0, 0]
      if (isCorner) lights.add("halfLight", TILE_COLORS[color]!, x, y, z, -right * WIDE.x, WIDE.y, -ahead * WIDE.z)
      else lights.add("light", TILE_COLORS[color]!, x, y, z, WIDE.x, WIDE.y, WIDE.z)
      for (const [n, paler] of PALER[color]!.entries()) {
        const [wide, up] = [(n ? 0.56 : 0.76) * (isCorner ? 0.66 : 1), (0.007 + n * 0.001) * ENLARGED]
        const [side, before] = [right * 0.19 * WIDE.x, ahead * 0.19 * WIDE.z]
        lights.add("glow", paler, x + side, y + up, z + before, WIDE.x * wide, 0.002, WIDE.z * wide)
      }
    }
}

/**
 * A door on a hinge: the middle of its foot, which way it faces when it is closed, how large it is, whether the hinge is on
 * its left (-1) or on its right (1), and how far it turns, in the sizes of the scripts in blender/rooms.
 */
export interface Door extends Place {
  wide: number
  high: number
  hinge: -1 | 1
  turns: number
}
/** From how near somebody has a door wide open, and from how far off it starts to open, in tiles. */
const OPENED = { near: 0.9, far: 1.35 }

type Passing = Pick<Walker, "rest" | "fromX" | "fromY" | "fromZ" | "toX" | "toY" | "toZ" | "progress">

/** How far a door is open for whoever is nearest on the way through it, 0 to 1. Those on another floor don't count. */
export function openFor(all: readonly Passing[], { x, y, z }: Point3, { near, far: farthest } = OPENED): number {
  const far = all.map(({ rest, fromX, fromY, fromZ, toX, toY, toZ, progress }) =>
    rest || Math.abs(fromY + (toY - fromY) * progress - y * ENLARGED) > 0.5
      ? Infinity
      : Math.hypot(fromX + (toX - fromX) * progress - x * ENLARGED, fromZ + (toZ - fromZ) * progress - z * ENLARGED),
  )
  return Math.min(1, Math.max(0, (farthest - Math.min(...far)) / (farthest - near)))
}

/** Has what is added next go with a door that is so far open, seen from the middle of its foot. */
export function onDoor(bits: Bits, { x, y, z, heading, wide, hinge, turns }: Door, open: number) {
  const [half, turned] = [(hinge * wide) / 2, heading - open * turns]
  bits.from({
    x: (x + (Math.cos(heading) - Math.cos(turned)) * half) * ENLARGED,
    y: y * ENLARGED,
    z: (z - (Math.sin(heading) - Math.sin(turned)) * half) * ENLARGED,
    heading: turned,
  })
}

/** The Night Club's door, on its step, as in blender/rooms/nightClub.py, and the colors of its boards, from the lowest up. */
const CLUB_DOOR: Door = {
  x: -2.575,
  y: 0.12,
  z: -1.475,
  heading: (49.4 * Math.PI) / 180,
  wide: 0.6,
  high: 1.12,
  hinge: 1,
  turns: 1.75,
}
const BOARDS = [0xcfcab0, 0xc8c3aa, 0xc0bba2, 0xb7b29a, 0xaeaa93, 0xa5a18c, 0x9c9985]

/** Pale, with an orange star. It swings out of the room for whoever comes or goes. */
function clubDoor(bits: Bits, all: Cast["all"]) {
  onDoor(bits, CLUB_DOOR, openFor(all, CLUB_DOOR))
  const [wide, board] = [CLUB_DOOR.wide * ENLARGED, (CLUB_DOOR.high / BOARDS.length) * ENLARGED]
  for (const [k, color] of BOARDS.entries())
    bits.add("box", color, 0, (k + 0.5) * board, 0, wide, board - 0.012, k % 2 ? 0.055 : 0.06)
  bits.add("box", 0x84878e, 0, 0.2, 0, wide * 0.94, 0.37, 0.075)
  for (const right of [-0.36, 0.36])
    for (const height of [0.09, 0.31]) bits.add("ball", 0xc8ccd2, right, height, 0.04, 0.045)
  bits.add("ball", 0x55575e, -0.36, 0.7, 0.05, 0.07)
  for (const [color, size] of [
    [0xb86a10, 1.14],
    [0xf0a01e, 1],
  ] as const)
    for (let k = 0; k < 5; k++)
      bits.add("cone", color, 0, 1.05, 0.09 - size / 22, size / 5, size / 3, 0.06, 0, 0, (k * Math.PI * 2) / 5)
}

/** The curtain of the Theater: its middle, how far it goes to either side, how high it hangs and how far down, as in blender/rooms/theater.py. */
const CURTAIN = { x: 0.55, z: -0.86, half: 2.6, bottom: 0.27, top: 1.65 }
/** How many folds each half of it has, and how much of its width is left when it is open. */
const [FOLDS, GATHERED] = [9, 0.17]

/** Two halves in folds, which move apart and together. */
function curtain(bits: Bits, time: number) {
  const { x, z, half, bottom, top } = CURTAIN
  const wide = (half * (1 - curtainAt(time) * (1 - GATHERED))) / FOLDS
  for (const side of [-1, 1])
    for (let k = 0; k < FOLDS; k++) {
      const across = x + side * (half - (k + 0.5) * wide)
      const color = k % 2 ? 0xc23a42 : 0xb02a34
      const [w, deep] = [Math.max(0.07, wide * 1.15) * ENLARGED, 0.13 * ENLARGED]
      bits.add("stick", color, across * ENLARGED, bottom * ENLARGED, z * ENLARGED, w, (top - bottom) * ENLARGED, deep)
    }
}

/** The Mall's escalators: how far to either side, where they start and end, how high they go and how wide a step is, as in blender/rooms/mall.py, and how much that is enlarged. */
const ESCALATORS = { x: 0.82, foot: 0.5, head: -0.84, up: 0.82, wide: 0.5, enlarged: 1.7 }

/** The steps go up on the left and down on the right, each with a yellow edge in front and at both sides. */
function escalators(bits: Bits, time: number) {
  const { x, foot, head, up, wide, enlarged } = ESCALATORS
  const half = 0.5 / ESCALATOR.steps
  for (const side of [-1, 1])
    // The first one is still under the floor where they come out.
    for (const share of [stepsAt(time)[0]! - 1 / ESCALATOR.steps, ...stepsAt(time)]) {
      const middle = side < 0 ? share : 1 - share
      // Those at the ends are partly under the floor already.
      const [front, back] = [Math.max(0, middle - half), Math.min(1, middle + half)]
      if (back <= front) continue
      const top = up * Math.min(1, middle) * enlarged - 0.006
      const [z, deep] = [foot + ((head - foot) * (front + back)) / 2, (foot - head) * (back - front)]
      bits.add("box", 0x4d4f55, side * x * enlarged, top - 0.08, z * enlarged, wide * enlarged, 0.16, deep * enlarged)
      const edge = (z + deep / 2) * enlarged - 0.012
      bits.add("box", 0xd0b03a, side * x * enlarged, top - 0.01, edge, wide * enlarged, 0.026, 0.03)
      for (const end of [-1, 1]) {
        const aside = (side * x + (end * wide) / 2) * enlarged - end * 0.02
        bits.add("box", 0xb89a2e, aside, top - 0.078, z * enlarged + 0.003, 0.04, 0.16, deep * enlarged)
      }
    }
}

/** The Mall's doors under its gallery, as in blender/rooms/mall.py, where rooms are enlarged a little more. */
const MALL_DOORS = { x: -2.59, y: 0, z: -0.542, heading: 0.626, wide: 0.79, high: 0.757 }
/** The same as OPENED for them. Guests come and go 1.03 off, out of sight, where the doors have to be closed. */
const SLID = { near: 0.6, far: 1 }

/** Two leaves of glass in metal frames, each with a golden bar and a plate to push, which slide apart for whoever comes or goes. */
function slidingDoors(bits: Bits, all: Cast["all"]) {
  const { x, y, z, heading, wide, high } = MALL_DOORS
  const [leaf, tall] = [(wide / 2) * ENLARGED, high * ENLARGED]
  const slid = openFor(all, MALL_DOORS, SLID) * 0.95
  bits.from({ x: x * ENLARGED, y: y * ENLARGED, z: z * ENLARGED, heading })
  for (const side of [-1, 1]) {
    /** `along` is 0 where the leaves meet and 1 at the frame, and `up` 0 at the bottom and 1 at the top. */
    const part = (form: Form, color: number, along: number, up: number, w: number, h: number, deep: number, tip = 0) =>
      bits.add(form, color, side * (along + slid) * leaf, up * tall, 0, w * leaf, h * tall, deep, 0, 0, tip)
    part("box", 0xc4c4d4, 0.5, 0.5, 1, 1, 0.03)
    part("light", 0x9ddcff, 0.5, 0.5, 0.88, 0.94, 0.036)
    part("light", 0x6fb4d0, 0.5, 0.855, 0.88, 0.23, 0.038)
    // Light on the glass.
    part("light", 0xd8f3ff, 0.7, 0.68, 0.09, 0.34, 0.04, -0.42)
    part("light", 0xd8f3ff, 0.5, 0.68, 0.035, 0.34, 0.04, -0.42)
    part("light", 0xd8f3ff, 0.34, 0.2, 0.07, 0.26, 0.04, -0.42)
    part("box", 0xc9ae4a, 0.5, 0.42, 0.98, 0.1, 0.05)
    part("box", 0xdcdce8, 0.34, 0.42, 0.4, 0.36, 0.08)
  }
}

/** The Ski Lodge's fishing door and its cuckoo clock, by the middle of that, as in blender/rooms/skiLodge.py. */
const DOOR: Door = { x: 1.65, y: 0.1, z: -2.13, heading: 0, wide: 0.52, high: 1.1, hinge: -1, turns: 1.7 }
const CLOCK = { x: 2.95, y: 1.52, z: 0.98, heading: (8 * Math.PI) / 180 }
/** How often the cuckoo comes out, how long for, and how often it calls. */
const CUCKOO = { every: 30, first: 12, lasts: 4.5, calls: 3 }

/** Adds pieces of a door in the sizes of the scripts in blender/rooms: how far to its right and how high up their middles are, how large they are, and their color. */
export const piecesOf =
  (bits: Bits) =>
  (
    side: number,
    up: number,
    w: number,
    tall: number,
    deep: number,
    color: number,
    form: "box" | "ball" | "disc" | "light" = "box",
  ) =>
    bits.add(form, color, side * ENLARGED, up * ENLARGED, 0, w * ENLARGED, tall * ENLARGED, deep * ENLARGED)

/** Its colors: the edges of its window and its panel are darker than the rest, and the panel is paler. */
const GREEN = { leaf: 0x8a9f58, edge: 0x55683a, panel: 0x9cb06e }

/**
 * A door with a half-round window, a panel and a golden knob on either side, as `door_leaf` in blender/gear.py with its hinge
 * on the left. It is added where `onDoor` says.
 */
function windowedDoor(bits: Bits, { wide, high }: Door, { leaf, edge, panel }: typeof GREEN) {
  const at = piecesOf(bits)
  const [sill, pane, knob] = [high * 0.71, wide * 0.49, wide * 0.37]
  at(0, high / 2, wide + 0.01, high + 0.01, 0.04, leaf)
  // A round window through it, whose lower half is behind a board, with a hill in the snow.
  at(0, sill, pane + 0.055, pane + 0.055, 0.07, edge, "disc")
  at(0, sill, pane, pane, 0.074, 0xcfeafa, "disc")
  at(pane * 0.1, sill, pane * 0.72, pane * 0.5, 0.077, 0x8fb5a0, "disc")
  at(0, sill - pane / 3, wide * 0.64, pane * 0.67, 0.08, leaf)
  at(0, sill, wide * 0.66, 0.022, 0.09, edge)
  at(0, high * 0.27, wide * 0.62, high * 0.34, 0.07, edge)
  at(0, high * 0.27, wide * 0.62 - 0.03, high * 0.34 - 0.03, 0.076, panel)
  at(knob, high * 0.48, 0.055, 0.13, 0.06, 0xd9a83a)
  at(knob, high * 0.49, 0.05, 0.05, 0.13, 0xd9a83a, "ball")
}

function lodge(bits: Bits, time: number) {
  onDoor(bits, DOOR, doorAt(time))
  windowedDoor(bits, DOOR, GREEN)

  bits.from({ x: CLOCK.x * ENLARGED, y: CLOCK.y * ENLARGED, z: CLOCK.z * ENLARGED, heading: CLOCK.heading })
  const swing = Math.sin(time * Math.PI) * 0.05
  const swinging = (side: number, up: number, w: number, tall: number, deep: number) =>
    bits.add("box", 0xd9a83a, side * ENLARGED, up * ENLARGED, 0.031, w * ENLARGED, tall * ENLARGED, deep * ENLARGED)
  swinging(swing / 2, -0.24, 0.012, 0.2, 0.012)
  swinging(swing, -0.35, 0.07, 0.07, 0.02)
  const t = (time - CUCKOO.first + CUCKOO.every) % CUCKOO.every
  const out = Math.min(1, Math.max(0, Math.min(t, CUCKOO.lasts - t) / 0.3))
  if (time < CUCKOO.first || out === 0) return
  const nod = Math.max(0, Math.sin((t / CUCKOO.lasts) * CUCKOO.calls * Math.PI * 2)) * 0.02
  const ahead = (0.05 + out * 0.12) * ENLARGED
  bits.add("ball", 0x3f8fd0, 0, (0.15 - nod) * ENLARGED, ahead, 0.11, 0.11, 0.15)
  bits.add("cone", 0xf0a02e, 0, (0.15 - nod) * ENLARGED, ahead + 0.06, 0.04, 0.07, 0.04, Math.PI / 2)
}

/** The Lighthouse's door, in the arch under its gallery, as in blender/rooms/lighthouse.py. */
const ARCHED: Door = { x: -0.85, y: 0, z: -1.9, heading: 0, wide: 0.54, high: 0.96, hinge: -1, turns: 1.9 }

/** Of planks, with a round top, a round window and a knob. It swings into the room for whoever comes or goes. */
function archedDoor(bits: Bits, all: Cast["all"]) {
  onDoor(bits, ARCHED, openFor(all, ARCHED))
  const at = piecesOf(bits)
  const half = ARCHED.wide / 2
  const top = ARCHED.high - half
  at(0, top / 2, half * 2, top, 0.05, 0xc99d5c)
  at(0, top, half * 2, half * 2, 0.05, 0xc99d5c, "disc")
  for (const side of [-0.6, -0.2, 0.2, 0.6]) {
    const high = top + half * Math.sqrt(1 - side * side)
    at(side * half, high / 2, 0.007, high, 0.053, 0x7c5a2a)
  }
  for (const up of [0.17, 0.52]) at(-0.16, up, 0.2, 0.034, 0.062, 0x77797e)
  at(0, top, 0.27, 0.27, 0.08, 0x8e9196, "disc")
  at(0, top, 0.2, 0.2, 0.084, 0x6f8792, "disc")
  at(0, top, 0.185, 0.185, 0.086, 0xbcd6e2, "disc")
  at(0.03, top + 0.03, 0.07, 0.07, 0.088, 0xf2f8fb, "disc")
  at(0.19, 0.42, 0.07, 0.07, 0.15, 0x9fa3a8, "ball")
  at(0.19, 0.29, 0.055, 0.11, 0.06, 0x77797e)
  at(0.19, 0.29, 0.014, 0.045, 0.064, 0x1c1a1e)
}

/** The Underground Pool's door to the boiler room, as DOOR in blender/rooms/undergroundPool.py. It opens out of the room. */
const GREEN_DOOR: Door = {
  x: -3.039,
  y: 0.012,
  z: -0.36,
  heading: (76 * Math.PI) / 180,
  wide: 0.61,
  high: 1.18,
  hinge: -1,
  turns: -1.5,
}
/** Its other side, as DOOR in blender/rooms/boilerRoom.py. It opens into that room. */
const BOILER_DOOR: Door = { x: -1, y: 0.012, z: -2.19, heading: 0, wide: 0.61, high: 1.18, hinge: -1, turns: 1.45 }
/** The colors of its planks, and of those and what is dark on them in the light of the boiler room. */
const PLANKS = [0x769c80, 0x6a9174, 0x7da488, 0x6f967a, 0x7aa184]
const LIT_PLANKS = [0x8fbf83, 0x84b378, 0x97c68b, 0x89b87d, 0x92c186]
const GRAIN = 0x5f8d57

/** Of planks, with a board at the top and one at the bottom, and a handle on both sides. Seen from the pool, it has two crossed boards
 * between those, and from the boiler room hinges. */
function plankDoor(bits: Bits, all: Cast["all"], door: Door) {
  const { x, z, heading, wide, high, turns } = door
  const isBehind = ({ fromX, fromZ, toX, toZ, progress }: Passing) =>
    (fromX + (toX - fromX) * progress - x * ENLARGED) * Math.sin(heading) +
      (fromZ + (toZ - fromZ) * progress - z * ENLARGED) * Math.cos(heading) <
    0
  // On the side that it swings to, it has to be open earlier.
  const open = [true, false].map((behind) =>
    openFor(
      all.filter((each) => isBehind(each) === behind),
      door,
      behind === turns < 0 ? { near: 1.1, far: 1.5 } : { near: 0.7, far: 1.2 },
    ),
  )
  onDoor(bits, door, Math.max(...open))
  const at = piecesOf(bits)
  const isLit = door === BOILER_DOOR
  const plank = wide / PLANKS.length
  at(0, high / 2, wide - 0.01, high - 0.01, 0.028, isLit ? 0x46683d : 0x3f644e)
  for (const [i, color] of (isLit ? LIT_PLANKS : PLANKS).entries()) {
    at((i - 2) * plank, high / 2 + (i % 2) * 0.004, plank - 0.012, high - 0.012, 0.04, color)
    if (!isLit) continue
    at((i - 2) * plank - 0.022, 0.42 + (i % 3) * 0.17, 0.005, 0.34, 0.042, GRAIN)
    at((i - 2) * plank + 0.02, 0.72 - (i % 2) * 0.24, 0.005, 0.26, 0.042, GRAIN)
  }
  for (const [up, tall] of [
    [0.08, 0.13],
    [high - 0.09, 0.14],
  ] as const) {
    at(0, up, wide, tall, 0.064, isLit ? 0x9cc18f : 0x8db598)
    for (const side of [-0.24, -0.12, 0, 0.12, 0.24]) at(side, up, 0.017, 0.017, 0.07, 0x44604f, "ball")
  }
  if (isLit) for (const up of [0.2, high - 0.2]) at(0.014 - wide / 2, up, 0.024, 0.13, 0.08, 0xaeb2bd)
  // The crossed boards go from one of those to the other.
  for (const side of door === GREEN_DOOR ? [-1, 1] : []) {
    const [long, tip] = [Math.hypot(0.9, 0.34), side * Math.atan2(0.34, 0.9)]
    const [w, deep] = [0.075 * ENLARGED, (side > 0 ? 0.06 : 0.054) * ENLARGED]
    bits.add("box", side > 0 ? 0x84ac8f : 0x7ba387, 0, 0.59 * ENLARGED, 0, w, long * ENLARGED, deep, 0, 0, tip)
  }
  at(0.235, 0.56, 0.06, 0.13, 0.066, 0x9a9da4)
  at(0.235, 0.58, 0.035, 0.035, 0.13, 0xd4d7dc, "ball")
  at(0.2, 0.575, 0.11, 0.026, 0.12, 0xc3c6cc, "ball")
}

/** The three fitting rooms of the Sport Shop: the middle of their front and which way that faces, how far apart they are, how
 * wide each is, and how high up the curtains hang, as in blender/rooms/sportShop.py. */
const FITTING_ROOMS = { x: -2.5, z: -1.15, heading: (65 * Math.PI) / 180, apart: 0.6, wide: 0.56, top: 1.39 }
/** How many folds each curtain has, and how much of its width is left when it is open. */
const PLEATS = { count: 5, gathered: 0.22 }

/** Folds of a curtain, `wide` when it is closed, to its left if that is negative. Open, they are gathered at `side`. */
function pleats(
  bits: Bits,
  open: number,
  { side, wide, up, high, ahead = 0 }: { side: number; wide: number; up: number; high: number; ahead?: number },
  colors: readonly [number, number],
  sway = (_fold: number) => 0,
) {
  const each = ((1 - open * (1 - PLEATS.gathered)) * wide) / PLEATS.count
  for (let k = 0; k < PLEATS.count; k++) {
    const [middle, across] = [side + (k + 0.5) * each, Math.max(0.09, Math.abs(each) * 1.2)]
    bits.add("stick", colors[k % 2]!, middle, up, ahead + sway(k), across, high, 0.12)
  }
}

/** How a curtain moves while somebody changes behind it. */
const swaying = (time: number, much: number) => (fold: number) => Math.sin(time * 9 + fold * 1.3) * much

/** How near to its curtain somebody is when it is wide open, and how much farther away when it is closed, before it and behind. */
const OPENS = { near: 0.17, before: 0.35, behind: 0.13 }

/** Curtains that open for whoever goes in or out, and sway while somebody changes behind them. */
function fittingRooms(bits: Bits, time: number, all: Cast["all"]) {
  const { heading, apart, wide, top } = FITTING_ROOMS
  const [x, z] = [FITTING_ROOMS.x * ENLARGED, FITTING_ROOMS.z * ENLARGED]
  const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
  bits.from({ x, y: 0, z, heading })
  for (const room of [-1, 0, 1]) {
    const middle = room * apart * ENLARGED
    let [open, isChanging] = [0, false]
    for (const walker of all) {
      const { toX, toZ, rest, outing } = walker
      if (!rest || !outing!.hangout.key.startsWith("change")) continue
      const side = (toX - x) * cos - (toZ - z) * sin
      if (Math.abs(side - middle) > 0.2) continue
      const far = (toX - x) * sin + (toZ - z) * cos
      open = Math.min(1, Math.max(0, 1 - (Math.abs(far) - OPENS.near) / (far > 0 ? OPENS.before : OPENS.behind)))
      isChanging ||= currentStep(walker)!.stay!.hidden === true
    }
    const hangs = { side: middle + (wide * ENLARGED) / 2, wide: -wide * ENLARGED, up: 0.02, high: top * ENLARGED }
    pleats(bits, open, hangs, [0xa8453a, 0x93382f], swaying(time, isChanging ? 0.02 : 0))
  }
}

/** The ball with its two seams, which rolls as it goes. */
function basketball(bits: Bits, time: number, all: Cast["all"]) {
  const game = gameOf(
    all.filter(({ outing }) => outing?.hangout.key.startsWith("hoops")),
    time,
  )
  const { x, y, z } = game ? basketballAt(game.time, game.began) : ON_THE_FLOOR
  const size = 2 * BASKETBALL
  bits.from({ x: 0, y: 0, z: 0, heading: 0 })
  bits.add("ball", 0xe8762c, x, y, z, size)
  bits.add("stick", 0x3a2a24, x, y, z, size * 1.02, 0.008, size * 1.02, z * 6)
  bits.add("stick", 0x3a2a24, x, y, z, size * 1.02, 0.008, size * 1.02, z * 6 + Math.PI / 2)
}

/**
 * Which bars of a digit are lit, from 0 to 9: the lowest bit is the one on top, the next ones go around to the right,
 * and the last is in the middle.
 */
const DIGITS = [0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f]
/**
 * Where the numbers over and under the targets are: their middles, how high they are and how far they lean back, as in
 * blender/rooms/danceLounge.py.
 */
const SCORES = { x: 0.93, y: 0.291, z: -1.847, high: 0.13, lean: 0.375 }
const COUNTDOWN = { x: 0.27, y: 1.74, z: -1.915, high: 0.27, lean: 0 }

/** How far the digits lean to the right. */
const SLANT = 0.13

/** Adds a number of two digits. */
function addNumber(bits: Bits, number: number, { x, y, z, high, lean }: typeof SCORES) {
  const [sin, cos] = [Math.sin(lean), Math.cos(lean)]
  const [half, thick] = [high / 2, high * 0.18]
  for (const [i, digit] of [Math.floor(number / 10) % 10, number % 10].entries())
    for (let bar = 0; bar < 7; bar++) {
      if (!((DIGITS[digit]! >> bar) & 1)) continue
      const isLevel = bar % 3 === 0
      const side = isLevel ? 0 : bar < 3 ? 1 : -1
      const up = bar === 0 ? half : bar === 3 ? -half : bar === 6 ? 0 : bar === 1 || bar === 5 ? half / 2 : -half / 2
      const [wide, tall] = isLevel ? [half, thick] : [thick, half]
      bits.add(
        "light",
        0xe8f0f4,
        (x + (i - 0.5) * high * 0.85 + side * half * 0.5 + up * SLANT) * ENLARGED,
        (y + up * cos) * ENLARGED,
        (z - up * sin) * ENLARGED,
        wide * ENLARGED,
        tall * ENLARGED,
        0.008,
        -lean,
        0,
        isLevel ? 0 : -SLANT,
      )
    }
}

/** The rings of a target, from the outside in, and how far it sinks behind the houses. */
const RINGS = [0.345, 0.325, 0.245, 0.165, 0.085]
const SINKS = 0.52

/** The targets of the Dance Lounge, each on a pole, with the score and the seconds that are left. */
function lounge(bits: Bits, time: number, match?: Match) {
  for (const [i, { side, raised, tipped }] of targetsAt(time, match).entries()) {
    if (raised <= 0) continue
    const { x, up, z } = TARGETS[i]!
    const y = up - SINKS * (1 - raised) ** 2
    const [sin, cos] = [Math.sin(tipped * -1.25), Math.cos(tipped * -1.25)]
    for (const [k, wide] of RINGS.entries()) {
      const color = k === 0 ? 0x2a2c3c : k % 2 === 0 ? 0xffffff : side ? 0x2f56c8 : 0xd9323a
      const [w, out] = [wide * ENLARGED, k * 0.006 * ENLARGED] // each ring lies on the one before
      const [high, ahead] = [y * ENLARGED - sin * out, z * ENLARGED + cos * out]
      bits.add("disc", color, x * ENLARGED, high, ahead, w, w, 0.03, tipped * -1.25)
    }
    bits.add("box", 0x6f7486, x * ENLARGED, (y - 0.22) * ENLARGED, (z - 0.03) * ENLARGED, 0.045, 0.42 * ENLARGED, 0.02)
  }
  for (const side of [0, 1])
    addNumber(bits, match ? scoreOf(match, side, time).points : 0, { ...SCORES, x: SCORES.x * (side ? 1 : -1) })
  const left = match ? Math.max(0, Math.ceil(timeLeft(match, time))) : 0
  addNumber(bits, 0, { ...COUNTDOWN, x: -COUNTDOWN.x })
  addNumber(bits, left, COUNTDOWN)
  for (const up of [-0.06, 0.06])
    bits.add("light", 0xe8f0f4, up * SLANT, (COUNTDOWN.y + up) * ENLARGED, COUNTDOWN.z * ENLARGED, 0.05, 0.05, 0.008)
}

/** The two leaves of the Phone Office's doors in its left wall, the front one first, as in
 * blender/rooms/phoneOffice.py. They open outward. */
const ENTRANCE = [1, -1].map((side): Door => ({
  x: -3.24,
  y: 0.36,
  z: -1.05 + side * 0.18,
  heading: Math.PI / 2,
  wide: 0.36,
  high: 1.11,
  hinge: side > 0 ? -1 : 1,
  turns: side * -1.6,
}))
/** Our receiver, etched on both leaves of them, of discs side by side on the glass: how far from where they meet and from the bottom
 * each is, in tiles, and how large. The grip comes first, and then its two cups. */
const ETCHED = Array.from({ length: 41 }, (_, k) => {
  const [size, lean] = [0.42, 0.6]
  const angle = Math.PI - (k - 12) * 0.083
  const end = k < 33 ? 1 : -1
  const [x, y, wide] =
    k < 25
      ? [0.6 + 0.74 * Math.cos(angle), 0.6 * Math.sin(angle), 0.2 + 0.09 * ((k - 12) / 12) ** 2]
      : [
          0.16 + ((k - 25) % 8) * 0.032,
          end * 0.5 - end * ((k - 25) % 8) * 0.006,
          0.4 - (((k - 25) % 8) - 3.5) ** 2 * 0.006,
        ]
  return {
    side: size * ((x - 0.12) * Math.cos(lean) - y * Math.sin(lean)),
    up: 1.16 + size * ((x - 0.12) * Math.sin(lean) + y * Math.cos(lean)),
    wide: wide * size,
  }
})
/** All who sit at a telephone there: their seats, and which way they face, in degrees, as in blender/rooms/phoneOffice.py. */
export const AT_TELEPHONES = [
  { x: 0.46, y: 0.2, z: -1.36, turn: 0 },
  { x: -0.46, y: 0.2, z: -1.36, turn: 0 },
  { x: 2.81, y: 0.14, z: -0.4, turn: -90 },
  { x: -0.34, y: 0.14, z: 0.95, turn: -90 },
  { x: 0.04, y: 0.14, z: 1.4, turn: 0 },
  { x: 0.8, y: 0.14, z: 0.95, turn: 90 },
  { x: 1.58, y: 0.14, z: 1.4, turn: 0 },
  { x: 2.3, y: 0.14, z: 0.95, turn: 90 },
]
/** Where a receiver is on its telephone and at an ear, seen from whoever sits there, in tiles, and how it is turned and then tipped. */
const RECEIVER = {
  down: { side: 0.325, up: 0.403, ahead: 0.59, turn: 0, tip: 0 },
  up: { side: 0.2, up: 0.31, ahead: 0.08, turn: -0.7, tip: -1.2 },
}
/** Which of the telephones stands a little askew, and how far that is turned. */
const ASKEW = { which: 5, turn: 0.14 }

/** Glass doors that open for whoever comes or goes. */
function glassDoors(bits: Bits, all: Cast["all"]) {
  for (const door of ENTRANCE) {
    onDoor(bits, door, openFor(all, door))
    const { wide, high, hinge } = door
    const side = -hinge
    const leaf = wide * ENLARGED
    const tall = high * ENLARGED
    /** `along` is 0 at the hinge and 1 at the other leaf, and `up` 0 at the bottom and 1 at the top. */
    const part = (form: Form, color: number, along: number, up: number, w: number, h: number, deep: number, tip = 0) =>
      bits.add(form, color, side * (along - 0.5) * leaf, up * tall, 0, w * leaf, h * tall, deep, 0, 0, side * tip)
    for (const [along, w] of [
      [0.05, 0.09],
      [0.975, 0.04],
    ] as const)
      part("box", 0xc3d2d5, along, 0.5, w, 1, 0.05)
    for (const up of [0.03, 0.97]) part("box", 0xc3d2d5, 0.5, up, 0.98, 0.06, 0.05)
    part("glass", 0x6fb0bb, 0.525, 0.5, 0.87, 0.9, 0.012)
    // Light on the glass, and our receiver, half on this leaf.
    for (const [along, w] of [
      [0.36, 0.1],
      [0.55, 0.04],
    ] as const)
      part("glass", 0xf2ffff, along, 0.64, w, 0.44, 0.016, -0.35)
    for (const { side: right, up, wide: across } of ETCHED)
      if (Math.sign(right) !== side && Math.abs(right) > 0.025)
        bits.add("disc", 0xcfe6ea, right + (side * leaf) / 2, up, 0.008, across, across, 0.001)
    // One plate over both leaves, with slanted shoulders, and bent handles on it.
    part("box", 0xdfe9ea, 0.5, 0.13, 0.98, 0.2, 0.066)
    part("box", 0xdfe9ea, 0.74, 0.27, 0.5, 0.2, 0.064)
    part("box", 0xdfe9ea, 0.45, 0.235, 0.27, 0.2, 0.062, -0.62)
    for (const up of [0.33, 0.47]) part("box", 0x9c6d40, 0.8, up, 0.07, 0.03, 0.17)
    bits.add("stick", 0xb98a5a, side * 0.3 * leaf, 0.31 * tall, 0.095, 0.036, 0.18 * tall, 0.036)
    bits.add("stick", 0xb98a5a, side * 0.3 * leaf, 0.31 * tall, -0.095, 0.036, 0.18 * tall, 0.036)
  }
}

/** The two leaves of the Pet Shop's front door up its steps, as UP and DOOR in blender/rooms/petShop.py. They open outward. */
const PET_DOORS = ([-1, 1] as const).map((side): Door => ({
  x: side * 0.26,
  y: 0.302,
  z: -2.23,
  heading: 0,
  wide: 0.52,
  high: 1.23,
  hinge: side,
  turns: side * 1.45,
}))

/** Cream leaves with a tall window in a golden frame, a blind behind it and a plate with a knob. They open for pets that move in too. */
function creamDoors(bits: Bits, { all, residents = new Map() }: Inside) {
  // But not for those that race, whose tube comes out beside the steps.
  const coming = [...residents.values()].filter(({ home }) => !home?.round)
  const pets = coming.map(({ x, y, z }): Passing => ({
    fromX: x,
    fromY: y,
    fromZ: z,
    toX: x,
    toY: y,
    toZ: z,
    progress: 0,
  }))
  const passing = [...all, ...pets]
  for (const door of PET_DOORS) {
    onDoor(bits, door, openFor(passing, door))
    const { wide, high, hinge } = door
    /** `along` is 0 at the hinge and 1 at the other leaf, and `up` 0 at the bottom and 1 at the top. */
    const part = (form: Form, color: number, along: number, up: number, w: number, h: number, deep: number, tip = 0) =>
      bits.add(
        form,
        color,
        hinge * (0.5 - along) * wide * ENLARGED,
        up * high * ENLARGED,
        0,
        w * wide * ENLARGED,
        h * high * ENLARGED,
        deep,
        0,
        0,
        tip,
      )
    part("box", 0xfbe68e, 0.5, 0.5, 1, 1, 0.05)
    part("box", 0xf3c63c, 0.5, 0.58, 0.54, 0.72, 0.07)
    part("box", 0x8f640f, 0.5, 0.58, 0.42, 0.64, 0.076)
    part("light", 0x86d5f0, 0.5, 0.58, 0.36, 0.6, 0.08)
    for (const [along, w] of [
      [0.44, 0.1],
      [0.58, 0.04],
    ] as const)
      part("light", 0xdff6fd, along, 0.5, w, 0.26, 0.084, -0.3)
    part("box", 0xf5e4bd, 0.5, 0.82, 0.36, 0.12, 0.088)
    part("box", 0xb9bcc4, 0.87, 0.44, 0.18, 0.14, 0.09)
    part("ball", 0x6d7078, 0.9, 0.44, 0.07, 0.03, 0.14)
  }
}

/** Who sits somewhere in a room, if anybody does. */
export const sitterAt = (all: Cast["all"], { x, z }: Pick<Point3, "x" | "z">) =>
  all.find(({ rest, toX, toZ }) => rest && Math.hypot(toX - x * ENLARGED, toZ - z * ENLARGED) < 0.1)

/** Where a receiver is seen from: the seat while it is down, and the head that it is at while it is up. */
const seenFrom = { x: 0, y: 0, z: 0, heading: 0, tilt: new THREE.Quaternion() }
const UPRIGHT = new THREE.Vector3(0, 1, 0)

/** The receivers of telephones, which whoever sits at one picks up while it is in the pose for that. */
function telephones(receivers: Receivers, all: Cast["all"], heads: readonly Place[]) {
  for (const [i, seat] of AT_TELEPHONES.entries()) {
    const sitter = sitterAt(all, seat)
    const rest = sitter?.rest
    const time = rest && ["phone", "doze", "gasp"].includes(rest.pose) ? rest.time : CALL.ends
    const share = onThePhone(time)
    const { down, up } = RECEIVER
    const mix = (part: keyof typeof down) => down[part] + (up[part] - down[part]) * share
    const jumps = time < CALL.picks ? Math.abs(Math.sin(time * 24)) * 0.03 : 0
    const from = seenFrom
    from.x = seat.x * ENLARGED
    from.y = seat.y * ENLARGED
    from.z = seat.z * ENLARGED
    from.tilt.setFromAxisAngle(UPRIGHT, (seat.turn * Math.PI) / 180)
    const head = sitter && heads[all.indexOf(sitter)]
    if (head) {
      from.x += (head.x - from.x) * share
      from.y += (head.y - from.y) * share
      from.z += (head.z - from.z) * share
      from.tilt.slerp(head.tilt!, share)
    }
    receivers.add(from, {
      side: mix("side") + share * (1 - share) * 0.3,
      up: mix("up") + jumps + share * (1 - share) * 0.4,
      ahead: mix("ahead"),
      turn: mix("turn") + (i === ASKEW.which ? ASKEW.turn * (1 - share) : 0),
      tip: mix("tip"),
      size: ENLARGED,
    })
  }
}

/** What shines while the reception's telephone rings: the grille over the phone box, on the wall around it too, and the lamp there. */
function ringingLamp(bits: Bits, all: Cast["all"]) {
  const rest = sitterAt(all, AT_TELEPHONES[0]!)?.rest
  const bright = rest?.pose === "phone" ? calling(rest.time) : 0
  if (bright === 0) return
  const color = (Math.round(185 * bright) << 16) | (Math.round(62 * bright) << 8) | Math.round(48 * bright)
  bits.from({ x: 1.92 * ENLARGED, y: 0, z: 0, heading: 0 })
  bits.add("flare", color, 0, 1.71 * ENLARGED, -2.08 * ENLARGED, 1.1 * ENLARGED, 0.6 * ENLARGED, 1)
  bits.add("flare", color, 0, 1.76 * ENLARGED, -1.55 * ENLARGED, 0.62 * ENLARGED, 0.62 * ENLARGED, 1, -0.7)
}

/** The water bottle in the Phone Office: its middle at the height that the fish swims at, how far out that is, and how many seconds it
 * takes once around, as in blender/rooms/phoneOffice.py. */
const BOTTLE = { x: -1.16, y: 0.57, z: 0.95, out: 0.141, lap: 40 }

/** A fish that swims around in it, seen at its front when the room opens. It bends along the bottle, or its tail would be outside. */
function fish(bits: Bits, time: number) {
  const angle = 0.2 + (time / BOTTLE.lap) * Math.PI * 2
  const up = Math.sin(time * 0.9) * 0.02
  /** Adds a part so far ahead of its middle, around the bottle. */
  const part = (
    form: Form,
    color: number,
    along: number,
    high: number,
    out: number,
    size: Point3,
    turn = 0,
    tip = 0,
  ) => {
    const at = angle + along / (BOTTLE.out * ENLARGED)
    const [x, z] = [BOTTLE.x + Math.sin(at) * BOTTLE.out, BOTTLE.z + Math.cos(at) * BOTTLE.out]
    bits.from({ x: x * ENLARGED, y: BOTTLE.y * ENLARGED, z: z * ENLARGED, heading: at })
    bits.add(form, color, 0, up + high, out, size.x, size.y, size.z, 0, turn, tip)
  }
  part("ball", 0xf08a35, 0, 0, 0, { x: 0.157, y: 0.099, z: 0.041 })
  part("cone", 0xe0702a, -0.13, 0, 0.012, { x: 0.115, y: 0.09, z: 0.02 }, Math.sin(time * 5) * 0.2, -Math.PI / 2)
  part("cone", 0xe0702a, -0.01, 0.036, 0.002, { x: 0.07, y: 0.045, z: 0.014 }, 0, 0.5)
  part("ball", 0xffffff, 0.042, 0.014, 0.015, { x: 0.029, y: 0.029, z: 0.02 })
  part("ball", 0x20262c, 0.046, 0.013, 0.023, { x: 0.014, y: 0.014, z: 0.012 })
}

/** The clocks on the right wall of the Phone Office, as in blender/rooms/phoneOffice.py: how many hours later it is there. */
const CLOCKS = [0, 5, 9].map((later, k) => ({ x: 3.175, y: 1.24, z: 1.02 + 0.36 * k, later }))

/** The hands of those clocks, which show the real time. */
function clockHands(bits: Bits, now: Date) {
  const minutes = now.getMinutes() + now.getSeconds() / 60
  for (const { x, y, z, later } of CLOCKS) {
    bits.from({ x: x * ENLARGED, y: y * ENLARGED, z: z * ENLARGED, heading: -Math.PI / 2 })
    for (const [angle, long, ahead] of [
      [((now.getHours() + later + minutes / 60) / 12) * Math.PI * 2, 0.08, 0],
      [(minutes / 60) * Math.PI * 2, 0.11, 0.003],
    ] as const)
      bits.add(
        "box",
        0x33404c,
        (Math.sin(angle) * long) / 2,
        (Math.cos(angle) * long) / 2,
        ahead,
        0.018,
        long,
        0.004,
        0,
        0,
        -angle,
      )
  }
}

/** The Gift Shop's door, as in blender/rooms/giftShop.py, and from how near somebody has it open: penguins come from 1.2 off outside. */
const SHOP_DOOR: Door = { x: 1.62, y: 0, z: -2.25, heading: 0, wide: 0.62, high: 1.25, hinge: 1, turns: 1.7 }
const SHOP_OPENED = { near: 0.65, far: 1.15 }

/** Of steel: a tall window with a slanted bar across it, a plate to push and one to kick. It opens outward for whoever comes or goes. */
function steelDoor(bits: Bits, all: Cast["all"]) {
  onDoor(bits, SHOP_DOOR, openFor(all, SHOP_DOOR, SHOP_OPENED))
  const at = piecesOf(bits)
  const { wide, high } = SHOP_DOOR
  at(0, high / 2, wide, high, 0.035, 0x858288)
  at(0, 0.68, 0.42, 1, 0.04, 0x565459)
  at(0, 0.7, 0.36, 0.92, 0.044, 0xbfe6f4)
  at(0.04, 0.95, 0.1, 0.34, 0.046, 0xe8f8ff)
  at(-0.01, 0.35, 0.36, 0.22, 0.048, 0x6a686e)
  bits.add("box", 0x6a686e, 0, 0.55 * ENLARGED, 0, 0.13 * ENLARGED, 0.6 * ENLARGED, 0.05 * ENLARGED, 0, 0, 0.62)
  at(-0.21, 0.66, 0.11, 0.26, 0.06, 0xc4c2c4)
  at(-0.21, 0.66, 0.035, 0.2, 0.1, 0xe2e0e0)
  at(0, 0.12, 0.4, 0.13, 0.05, 0xb2b0b4)
}

/** The Coffee Shop's front door, on its deck, as in blender/rooms/coffeeShop.py. Penguins come from its left outside. */
const CAFE_DOOR: Door = { x: -0.15, y: 0.15, z: -2.25, heading: 0, wide: 0.6, high: 1.14, hinge: 1, turns: 1.7 }

/** Of wood, with a blind before its glass, two bars across that, and a brass handle. It opens outward for whoever comes or goes. */
function cafeDoor(bits: Bits, all: Cast["all"]) {
  onDoor(bits, CAFE_DOOR, openFor(all, CAFE_DOOR, SHOP_OPENED))
  const at = piecesOf(bits)
  const { wide, high } = CAFE_DOOR
  const [low, tall] = [0.36, high - 0.45]
  const middle = low + tall / 2
  at(0, high / 2, wide, high, 0.036, 0x7a4f38)
  for (const side of [-1, 1]) at(side * (wide / 2 - 0.045), high / 2, 0.08, high - 0.01, 0.05, 0x94664a)
  for (const up of [0.17, high - 0.05]) at(0, up, wide - 0.1, up < 0.5 ? 0.3 : 0.09, 0.048, 0x8a5c42)
  at(0, 0.17, wide - 0.2, 0.2, 0.056, 0x9c6e50)
  at(0, middle, wide - 0.17, tall, 0.04, 0xcfe4f0)
  at(0.08, middle - 0.14, 0.06, tall - 0.34, 0.042, 0xeef7fb)
  // The blind is half down, with a cord.
  for (let k = 0; k < 7; k++) at(0, high - 0.125 - k * 0.042, wide - 0.19, 0.034, 0.05, k % 2 ? 0xd9b48c : 0xe6c6a0)
  at(0.13, high - 0.46, 0.008, 0.1, 0.054, 0x6a4a34)
  at(0.13, high - 0.52, 0.026, 0.03, 0.06, 0xc99a34, "ball")
  for (const up of [low + 0.01, middle - 0.1]) at(0, up, wide - 0.17, 0.028, 0.052, 0x94664a)
  at(-0.225, 0.52, 0.05, 0.17, 0.06, 0xb8862a)
  at(-0.225, 0.53, 0.05, 0.05, 0.15, 0xe0b04a, "ball")
}

/** The curtain at the end of the runway: its middle, how far it goes to either side and how high up it hangs, and how near a model
 * is, in tiles, when it is open and when it starts to be. */
const RUNWAY = { x: -0.35, z: -2.09, half: 0.29, up: 0.1, high: 0.66, near: 0.3, far: 0.75 }
/** The way into the changing room: the corner of the brick wall that it is in, and which way that faces, where the curtain is
 * gathered along it and how far before it, how wide and how high that is, and its middle. */
const CHANGING = {
  x: -2.32,
  z: -0.46,
  heading: (75.2 * Math.PI) / 180,
  side: 1.57,
  ahead: 0.1,
  wide: 0.75,
  up: 0.015,
  high: 1,
  middle: { x: -1.92, y: 0, z: -1.59 },
}
/** From how near somebody has that open. Whoever changes is farther behind it. */
const PARTED = { near: 0.45, far: 0.95 }
const PURPLE = [0x7a5096, 0x64407e] as const

/** A size of the scripts in blender/rooms, in tiles. */
const enlarged = (size: number) => size * ENLARGED

/** Curtains that open for a model on its way to the runway or back, and for whoever goes into the changing room or comes out. */
function shopCurtains(bits: Bits, time: number, all: Cast["all"]) {
  const { x, z, half, up, high, near, far } = RUNWAY
  const models = all.filter(({ outing }) => outing!.hangout.key.startsWith("model "))
  const open = 1 - between(Math.min(...models.map(({ toZ }) => Math.abs(toZ - enlarged(z)))), near, far)
  bits.from({ x: enlarged(x), y: 0, z: enlarged(z), heading: 0 })
  for (const side of [-half, half])
    pleats(bits, open, { side: enlarged(side), wide: enlarged(-side), up: enlarged(up), high: enlarged(high) }, PURPLE)

  const { side, ahead, wide, middle } = CHANGING
  const isChanging = all.some(({ rest, outing }) => rest && outing!.hangout.key.startsWith("tryOn "))
  bits.from({ x: enlarged(CHANGING.x), y: 0, z: enlarged(CHANGING.z), heading: CHANGING.heading })
  const hangs = { side: enlarged(side), wide: enlarged(-wide), ahead: enlarged(ahead) }
  const tall = { up: enlarged(CHANGING.up), high: enlarged(CHANGING.high) }
  pleats(bits, openFor(all, middle, PARTED), { ...hangs, ...tall }, PURPLE, swaying(time, isChanging ? 0.02 : 0))
}

/** The Gift Shop's chest: the middle of its foot and which way it faces, how large it is, how high its lid goes over it, and how far that
 * tips back, as in blender/rooms/giftShop.py. */
const CHEST = {
  x: 2.32,
  z: 0.25,
  heading: (-14 * Math.PI) / 180,
  wide: 0.4,
  deep: 0.27,
  high: 0.17,
  lid: 0.115,
  tips: 1.6,
  planks: 7,
}
const [RED, BRASS, PALE_BRASS] = [0xa83038, 0xcf9a1a, 0xf2c84a]

/** The lid of the chest, which opens for whoever looks in, and the shine of the gold in there. */
function chestLid(bits: Bits, all: Cast["all"]) {
  const { x, z, heading, wide, deep, high, lid, tips, planks } = CHEST
  const seeker = all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith("treasure "))
  const time = seeker?.rest!.time ?? 0
  const open = between(time, LID.opens, LID.open) - between(time, LID.closes, LID.closed)
  const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
  const hinge = {
    x: (x - (sin * deep) / 2) * ENLARGED,
    y: high * ENLARGED,
    z: (z - (cos * deep) / 2) * ENLARGED,
    heading,
  }
  bits.from({ ...hinge, tilt: new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(cos, 0, -sin), -open * tips) })
  for (let k = 0; k < planks; k++) {
    const angle = ((k + 0.5) / planks) * Math.PI
    const [out, up] = [(Math.cos(angle) * deep) / 2, Math.sin(angle) * lid + 0.012]
    const slope = Math.atan2(lid * Math.cos(angle), (deep / 2) * Math.sin(angle))
    const long = (Math.hypot(lid * Math.cos(angle), (deep / 2) * Math.sin(angle)) * Math.PI * 1.08) / planks
    const plank = (color: number, side: number, w: number, thick: number) =>
      bits.add(
        ...(["box" as const, color, side * ENLARGED, up * ENLARGED, (deep / 2 + out) * ENLARGED] as const),
        ...([w * ENLARGED, thick * ENLARGED, long * ENLARGED, slope] as const),
      )
    plank(RED, 0, wide, 0.016)
    for (const side of [-1, 1]) plank(BRASS, side * (wide / 2 - 0.022), 0.056, 0.034)
  }
  const at = (color: number, side: number, up: number, ahead: number, w: number, tall: number, long: number) =>
    bits.add(
      "box",
      color,
      side * ENLARGED,
      up * ENLARGED,
      ahead * ENLARGED,
      w * ENLARGED,
      tall * ENLARGED,
      long * ENLARGED,
    )
  for (const side of [-1, 1])
    for (const [up, long] of [
      [0.03, 0.96],
      [0.06, 0.8],
      [0.09, 0.56],
    ] as const)
      at(RED, side * (wide / 2 - 0.02), up, deep / 2, 0.02, 0.034, deep * long)
  at(PALE_BRASS, 0, 0.016, deep, wide + 0.014, 0.03, 0.016)
  const [lock, before] = [0.075 * ENLARGED, (deep + 0.012) * ENLARGED]
  bits.add("ball", BRASS, 0, 0, before, lock, lock, lock * 0.4)
  if (open < 0.02) return
  bits.from({ ...hinge, tilt: undefined })
  const shine = Math.round(115 * open)
  const color = (shine << 16) | (Math.round(shine * 0.75) << 8) | Math.round(shine * 0.2)
  bits.add("flare", color, 0, 0.1 * ENLARGED, (deep / 2) * ENLARGED, 0.72 * ENLARGED, 0.56 * ENLARGED, 1, -0.6)
}

/** The block with jewels on the till, as in blender/rooms/giftShop.py, where a guest stands before it, and when it turns, in seconds
 * after that guest has come. */
const JEWELS = { x: 2.35, y: 0.36, z: -0.33, heading: 0.75, guest: { x: 1.9, z: -0.5 }, turns: { from: 0.3, to: 2.9 } }

/** It turns around once, so that a guest sees what hangs on each of its four sides. */
function jewels(bits: Bits, all: Cast["all"]) {
  const { x, y, z, heading, guest, turns } = JEWELS
  const time = sitterAt(all, guest)?.rest!.time ?? 0
  const turned = heading + between(time, turns.from, turns.to) * Math.PI * 2
  const place = { x: x * ENLARGED, y: y * ENLARGED, z: z * ENLARGED }
  const at = piecesOf(bits)
  /** Adds something so far to the right and up on the side that it is seen from, and how far before that. */
  const on = (
    form: Form,
    color: number,
    side: number,
    up: number,
    w: number,
    tall = w,
    long = w,
    tip = 0,
    out = 0.095,
  ) => {
    const [across, high, ahead] = [side * ENLARGED, up * ENLARGED, out * ENLARGED]
    bits.add(form, color, across, high, ahead, w * ENLARGED, tall * ENLARGED, long * ENLARGED, 0, 0, tip)
  }
  bits.from({ ...place, heading: turned })
  at(0, 0.012, 0.2, 0.024, 0.2, 0xa07848)
  at(0, 0.125, 0.17, 0.2, 0.17, 0xcca670)
  at(0, 0.228, 0.155, 0.008, 0.155, 0xe4c48c)
  bits.add("stick", 0xcca670, 0, 0.23 * ENLARGED, 0, 0.075 * ENLARGED, 0.05 * ENLARGED)
  bits.add("stick", 0xe4c48c, 0, 0.275 * ENLARGED, 0, 0.09 * ENLARGED, 0.022 * ENLARGED)
  // Pearls.
  on("box", 0x8a6a3c, 0, 0.2, 0.014, 0.014, 0.03)
  for (let k = 0; k < 14; k++) {
    const angle = (k / 14) * Math.PI * 2
    on("ball", 0xf8f4ea, Math.sin(angle) * 0.048, 0.127 + Math.cos(angle) * 0.066, 0.025)
  }
  // Drops on golden chains, an amber one here and a red one on the side across from it.
  for (const [side, color] of [
    [1, 0xe08a24],
    [3, 0xd8263a],
  ] as const) {
    bits.from({ ...place, heading: turned + (side * Math.PI) / 2 })
    on("box", 0x8a6a3c, 0, 0.2, 0.014, 0.014, 0.03)
    for (const way of [-1, 1]) on("box", 0xe0b040, way * 0.014, 0.145, 0.006, 0.11, 0.006, way * 0.24)
    on("ball", color, 0, 0.08, 0.042, 0.052, 0.026)
  }
  // A silver bracelet with a blue stone, and a dark one.
  bits.from({ ...place, heading: turned + Math.PI })
  for (const [side, up, r, color, stone] of [
    [-0.03, 0.165, 0.034, 0xb8c0cc, 0x5ac0e8],
    [0.035, 0.085, 0.03, 0x3a2a4a, 0xe04a6a],
  ] as const)
    for (let k = 0; k < 9; k++) {
      const angle = (k / 9) * Math.PI * 2
      on("ball", k ? color : stone, side + Math.sin(angle) * r, up - Math.cos(angle) * r, k ? 0.017 : 0.026)
    }
}

type Receivers = Pick<PropLayer, "add">
/** Where newspapers lie in the Book Room, with the title away from the viewer: at the bottom of the bin, right at the end of the belt
 * to it, and on the news desk, as in blender/rooms/bookRoom.py. */
const lying = (x: number, y: number, z: number) => ({
  side: x * ENLARGED,
  up: y * ENLARGED,
  ahead: z * ENLARGED,
  turn: Math.PI,
})
const [BIN, EDGE, NEWS_DESK] = [lying(-0.18, 0.03, 1.7), lying(-0.4, 0.33, 1.7), lying(1.12, 0.22, -0.99)]
/** The belts into the press and out of it: where they begin, which way they go, how steeply down, and how long they are. */
const beltAt = (x: number, y: number, z: number, heading: number, slope: number, long: number) => ({
  x: x * ENLARGED,
  y: y * ENLARGED,
  z: z * ENLARGED,
  heading,
  long: long * ENLARGED,
  tilt: new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(Math.cos(heading), 0, -Math.sin(heading)), slope),
})
const INTO = beltAt(-3.05, 0.64, 0.55, (48 * Math.PI) / 180, (10 * Math.PI) / 180, 1.6)
const OUT_OF = beltAt(-1.55, 0.26, 1.7, Math.PI / 2, 0, 1.15)
const BELT = { top: 0.07 * ENLARGED, wide: 0.36 * ENLARGED, wheels: [0.4, 0.85, 1.3], side: -0.225 * ENLARGED }
/** The middle of the roller between them. */
const ROLLER = {
  x: -1.72 * ENLARGED,
  y: 0.55 * ENLARGED,
  z: 1.68 * ENLARGED,
  r: 0.13 * ENLARGED,
  long: 0.66 * ENLARGED,
}
/** How far apart the papers on the belts are, and for which share of the time between two of them one falls into the bin. */
const [APART, FALLS] = [0.5 * ENLARGED, 0.05]
/** They come out from under a cover, and go into the press: so far beyond the ends of a belt they are out of sight. */
const COVERED = 0.14 * ENLARGED

/** Adds a belt, on which one of the papers is so far along. */
function belt(bits: Bits, on: typeof INTO, along: number) {
  bits.from(on)
  for (let at = along % APART; at < on.long + COVERED + APART; at += APART) {
    const [paper, seam] = [at - COVERED, at - COVERED - APART / 2]
    if (paper < on.long + (on === INTO ? COVERED : 0))
      addNewspapers(bits, { up: BELT.top, ahead: paper, turn: Math.PI / 2 })
    if (seam > 0 && seam < on.long) bits.add("box", 0x3c3d4c, 0, BELT.top, seam, BELT.wide, 0.008, 0.02)
  }
}

/** Something on its way from one place to another, so far, 0 to 1, across and up or down. */
const onTheWay = (from: typeof BIN, to: typeof BIN, across: number, up = across) => ({
  side: from.side + (to.side - from.side) * across,
  up: from.up + (to.up - from.up) * up,
  ahead: from.ahead + (to.ahead - from.ahead) * across,
  turn: from.turn + (to.turn - from.turn) * across,
})

/** Papers go into the press and come out of it, fall into the bin, lie on the news desk, and are handed to whoever wants one. */
function newspapers(bits: Bits, { printed, inBin, onDesk, sale }: Press) {
  const [share, moved] = [printed % 1, printed * APART]
  belt(bits, INTO, moved)
  // Its little wheels, with a spoke each.
  for (const wheel of BELT.wheels)
    bits.add("box", 0x9fa3b4, BELT.side, 0, wheel * ENLARGED, 0.02, 0.16, 0.03, moved / 0.09)
  // The first of them falls off the end as soon as its middle is over that.
  belt(bits, OUT_OF, OUT_OF.long + COVERED + moved + FALLS * APART)

  bits.from({ x: 0, y: 0, z: 0, heading: 0 })
  for (let k = 0; k < 4; k++) {
    const angle = (k * Math.PI) / 2 - moved / ROLLER.r
    const [x, y] = [ROLLER.x + Math.cos(angle) * ROLLER.r, ROLLER.y + Math.sin(angle) * ROLLER.r]
    bits.add("box", 0x8a837a, x, y, ROLLER.z, 0.03, 0.03, ROLLER.long, 0, 0, angle)
  }
  const fallen = Math.max(0, (share - 1 + FALLS) / FALLS)
  if (fallen > 0) addNewspapers(bits, onTheWay(EDGE, { ...BIN, up: BIN.up + inBin * NEWSPAPER }, fallen, fallen ** 2))
  addNewspapers(bits, BIN, inBin)

  const guest = sale && !currentStep(sale.guest)!.gear ? sale.guest : undefined
  addNewspapers(bits, NEWS_DESK, onDesk - Number(guest !== undefined))
  if (!guest) return
  // In a bow over the desk, from the pile into the flippers of a guest.
  const away = between(sale!.seller.rest!.time, 0.1, REACH.there)
  const { toX, toY, toZ, heading } = guest
  const { ahead, up } = NEWS_IN_FLIPPERS
  const paper = onTheWay(
    { ...NEWS_DESK, up: NEWS_DESK.up + (onDesk - 1) * NEWSPAPER },
    {
      side: toX + Math.sin(heading) * ahead,
      up: toY + up,
      ahead: toZ + Math.cos(heading) * ahead,
      turn: Math.PI + Math.atan2(-Math.sin(heading), -Math.cos(heading)),
    },
    away,
  )
  addNewspapers(bits, { ...paper, up: paper.up + away * (1 - away) * 0.9 })
}

const PARTS: Partial<
  Record<RoomName, (bits: Bits, time: number, inside: Inside, receivers?: Receivers, heads?: readonly Place[]) => void>
> = {
  bookRoom(bits, _, { press }) {
    if (press) newspapers(bits, press)
  },
  coffeeShop: (bits, _, { all }) => cafeDoor(bits, all),
  dojo: (bits, time) => crackLight(bits, time),
  danceLounge: (bits, time, inside) => lounge(bits, time, inside.lounge?.match),
  nightClub(bits, time, { all }) {
    danceFloor(bits, time)
    clubDoor(bits, all)
  },
  giftShop(bits, time, { all }) {
    steelDoor(bits, all)
    shopCurtains(bits, time, all)
    chestLid(bits, all)
    jewels(bits, all)
  },
  lighthouse: (bits, _, { all }) => archedDoor(bits, all),
  spa: (bits, time, { all }) => spaParts(bits, time, all),
  theater: curtain,
  mall(bits, time, { all }) {
    escalators(bits, time)
    slidingDoors(bits, all)
  },
  petShop: (bits, _, inside) => creamDoors(bits, inside),
  phoneOffice(bits, time, { all }, receivers, heads = []) {
    glassDoors(bits, all)
    ringingLamp(bits, all)
    fish(bits, time)
    clockHands(bits, new Date())
    if (receivers) telephones(receivers, all, heads)
  },
  rooftop: (bits, time, { all }) => rooftopParts(bits, time, all),
  skiLodge: lodge,
  boilerRoom(bits, time, { all }) {
    plankDoor(bits, all, BOILER_DOOR)
    boilerParts(bits, time, all)
  },
  beacon: (bits, time, { all }) => launchPad(bits, time, all),
  commandRoom: (bits, _, { all, shaft }) => commandLift(bits, all, shaft),
  pizzaParlor(bits, time, { all }) {
    frontDoors(bits, all)
    swingDoors(bits, all)
    conveyor(bits, time)
  },
  surfShop(bits, _, { limbo }) {
    const { up, roll } = limbo?.bar ?? { up: HEIGHTS[0], roll: 0 }
    bits.add("box", 0xe0564a, BAR.x, up, BAR.z, 0.035, 0.035, 0.76, 0, 0, roll)
    for (const side of [-0.2, 0, 0.2])
      bits.add("box", 0xffffff, BAR.x, up, BAR.z + side, 0.037, 0.037, 0.07, 0, 0, roll)
  },
  sportShop(bits, time, { all }) {
    fittingRooms(bits, time, all)
    basketball(bits, time, all)
  },
  undergroundPool: (bits, _, { all }) => plankDoor(bits, all, GREEN_DOOR),
}

/** Adds what changes in a room itself, such as its lights, after so many seconds there, or for those who are in it. Telephones need
 * a layer for their receivers, and the `heads` of those in the room, at which these are. */
export function addRoomParts(
  bits: Bits,
  room: RoomName,
  time: number,
  inside: Inside,
  receivers?: Receivers,
  heads?: readonly Place[],
) {
  PARTS[room]?.(bits.from({ x: 0, y: 0, z: 0, heading: 0 }), time, inside, receivers, heads)
}

const PIECES: Partial<Record<RoomName, (pieces: Pieces, time: number, inside: Inside) => void>> = {
  beacon: (pieces, time, { all }) => moveBeacon(pieces, time, all),
  danceLounge: () => setLamp(1), // the shimmer of the neon, which is made of the same as the light of a lamp
  dojo: (pieces, _, { all }) => moveDojo(pieces, all),
  hotel: (pieces, _, { all }) => moveHotel(pieces, all),
  rooftop: (pieces, time, { all }) => moveRooftop(pieces, time, all),
  mineShack: (pieces, _, { all }) => moveMineShack(pieces, all),
  school: (pieces, time, { all }) => moveSchool(pieces, time, all),
  spa: (pieces, _, { all }) => moveSpa(pieces, all),
  surfShop: (pieces, time, { all }) => moveSurfShop(pieces, time, all),
  attic: (pieces, _time, { all }) => moveAttic(pieces, all),
}

/** Moves the pieces of a room's model that `m.piece` made. */
export function movePieces(room: RoomName, pieces: Pieces, time: number, inside: Inside) {
  PIECES[room]?.(pieces, time, inside)
}
