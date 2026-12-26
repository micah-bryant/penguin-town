import * as THREE from "three"
import type { Bits } from "./held"
import type { Place } from "./penguins"
import { BEAT } from "./poses"

// What moves by itself in rooms, wherever a script marks it with `m.moving("<name>", <size>)`.

/** So many beats a second: slow enough that nothing ever flashes more than twice in one. */
const BEATS = BEAT / Math.PI
/** Which of five colors a tile of a dance floor has. On each beat all of them change, and two side by side never have the same. */
export const tileColor = (i: number, k: number, time: number) => (i * 2 + k * 3 + Math.floor(time * BEATS) * 3) % 5

/** How often a second the cones of loudspeakers swell, and how much, as in the original. */
const PULSE = { often: 2, grows: 0.09 }

/** Its shape from the edge to the middle, as how far out and up: a ring around it, rubber, the cone, and a cap. */
const PROFILE = [
  [1, 0],
  [1, 0.1],
  [0.86, 0.13],
  [0.8, 0.1],
  [0.7, 0.07],
  [0.38, 0.01],
  [0.34, 0.07],
  [0.18, 0.11],
  [0, 0.11],
] as const
/** Its color from so far out on. The cone itself is darker toward its top, at -Z, as the light falls into it from above. */
const SHADES = [
  [0.93, 0x7d828a],
  [0.8, 0xaab0b8],
  [0.7, 0x2c2e34],
  [0.36, 0xb9bec5],
  [0.2, 0x565a62],
  [0, 0x33363d],
] as const
const CONE_TOP = new THREE.Color(0x5c6068)

/** The shape of a loudspeaker's cone, facing up and reaching 1 to all sides. */
export function speakerCone() {
  const profile = PROFILE.map(([out, up]) => new THREE.Vector2(out, up))
  const cone = new THREE.LatheGeometry(profile, 24).toNonIndexed()
  const corners = cone.getAttribute("position")
  const color = new THREE.Color()
  const colors: number[] = []
  // Each side of it is made of two triangles.
  for (let i = 0; i < corners.count; i += 6) {
    const middle = new THREE.Vector3()
    for (let k = 0; k < 6; k++) middle.add(new THREE.Vector3().fromBufferAttribute(corners, i + k))
    middle.divideScalar(6)
    const far = Math.hypot(middle.x, middle.z)
    color.set(SHADES.find(([from]) => far >= from)![1])
    if (far > 0.36 && far < 0.7) color.lerp(CONE_TOP, 0.5 - middle.z / far / 2)
    for (let k = 0; k < 6; k++) colors.push(...color)
  }
  return cone.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3))
}

/** One cone, which swells quickly and goes back slowly. */
function loudspeaker(bits: Bits, time: number, size: number) {
  const swell = 1 + Math.sin(Math.PI * Math.sqrt((time * PULSE.often) % 1)) * PULSE.grows
  bits.add("speaker", 0xffffff, 0, 0, 0, size * swell)
}

/** The shape of a tongue of a fire, 1 high, which curls to its right. */
export function flameTongue() {
  const profile = Array.from({ length: 9 }, (_, k) => {
    const wide = 0.24 * Math.sin(Math.PI * Math.min(1, 0.18 + 0.1025 * k)) ** 0.9 * (1 - 0.056 * k)
    return new THREE.Vector2(wide, k / 8)
  })
  const tongue = new THREE.LatheGeometry(profile, 10).scale(1, 1, 0.45)
  const corners = tongue.getAttribute("position")
  for (let i = 0; i < corners.count; i++) {
    const up = corners.getY(i)
    corners.setX(i, corners.getX(i) + 0.1 * Math.sin(up * 4.4) * up)
  }
  return tongue
}

/** The tongues of a fire: how far to its right each is, how high and how wide it is, and which way it curls. */
const TONGUES = [
  { side: 0, high: 1, wide: 1, curls: 1 },
  { side: -0.17, high: 0.62, wide: 0.62, curls: -1 },
  { side: 0.18, high: 0.7, wide: 0.67, curls: 1 },
]
/** From the outside in: its color, how large it is for its tongue, and how far before it. */
const HEAT = [
  { color: 0xff8420, share: 1, ahead: 0 },
  { color: 0xffb52e, share: 0.72, ahead: 0.06 },
  { color: 0xfff0a8, share: 0.42, ahead: 0.11 },
]

/** Tongues that lick up and sway, each in its own time, and small ones that come loose from their tips and go out. */
function fire(bits: Bits, time: number, size: number) {
  for (const [i, { side, high, wide, curls }] of TONGUES.entries()) {
    const lick = 1 + Math.sin(time * 7.3 + i * 2.1) * 0.2 + Math.sin(time * 11.9 + i * 4) * 0.1
    const sway = Math.sin(time * 4.7 + i * 2) * 0.16
    for (const { color, share, ahead } of HEAT) {
      const [w, tall] = [size * wide * share * (1.15 - lick * 0.15), size * high * share * lick]
      bits.add("flame", color, side * size * share, 0, ahead * size, w * curls, tall, w, 0, 0, sway)
    }
  }
  for (const i of [0, 1]) {
    const t = (time * 1.1 + i / 2) % 1
    const [side, up] = [Math.sin(time * 3 + i * 3) * 0.12, 0.7 + t * 0.55]
    for (const { color, share, ahead } of HEAT.slice(0, 2)) {
      const each = size * 0.36 * share * Math.sin(Math.PI * t)
      bits.add("flame", color, side * size, up * size, ahead * size, each, each * 1.2, each)
    }
  }
}

/** How the neon penguin dances: how far it leans, how high it holds its left and right flippers, and where its feet are. */
const STEPS = [
  { leans: 0, flippers: [-0.03, 0.15], feet: [-0.06, -0.15, 0.07, -0.14] },
  { leans: 0.16, flippers: [0.15, 0.13], feet: [-0.1, -0.13, 0.05, -0.16] },
  { leans: 0, flippers: [0.15, -0.03], feet: [-0.07, -0.14, 0.06, -0.15] },
  { leans: -0.16, flippers: [0.02, 0.02], feet: [-0.05, -0.16, 0.1, -0.13] },
] as const
const ellipse = (x: number, y: number, wide: number, high: number) =>
  Array.from({ length: 21 }, (_, k) => {
    const angle = (k * Math.PI) / 10
    return new THREE.Vector2(x + Math.cos(angle) * wide, y + Math.sin(angle) * high)
  })
/** The glass tubes of each step, as short straight pieces: their middles, how long they are, and how far they are turned. */
const TUBES = STEPS.map(({ leans, flippers, feet }) => {
  const lines = [
    ellipse(0, 0, 0.087, 0.135),
    ...flippers.map((up, i) => {
      const bend = [0.08, 0.05, 0.13, up * 0.7 + 0.04, 0.17, up, 0.12, up * 0.55 - 0.02, 0.085, -0.01]
      const points = [0, 2, 4, 6, 8].map((k) => new THREE.Vector2(bend[k]! * (i ? 1 : -1), bend[k + 1]))
      return new THREE.SplineCurve(points).getPoints(10)
    }),
  ].map((line) => line.map((point) => point.rotateAround(new THREE.Vector2(), leans)))
  lines.push(ellipse(feet[0], feet[1], 0.035, 0.018), ellipse(feet[2], feet[3], 0.035, 0.018))
  return lines.flatMap((line) =>
    line.slice(1).map((to, k) => {
      const [x, y] = [to.x - line[k]!.x, to.y - line[k]!.y]
      return { x: to.x - x / 2, y: to.y - y / 2, long: Math.hypot(x, y) + 0.006, turn: Math.atan2(-x, y) }
    }),
  )
})
/** Its eyes and its beak. */
const FACE = [
  { x: -0.015, y: 0.075, color: 0xffffff },
  { x: 0.05, y: 0.075, color: 0xffffff },
  { x: 0.018, y: 0.035, color: 0xffb52e },
]

/** A penguin in neon, which takes another step on every beat, with the tiles of the dance floor. */
function neonDancer(bits: Bits, time: number, size: number) {
  const step = Math.floor(time * BEATS) % STEPS.length
  const [thick, deep] = [0.02 * size, 0.006 * size] // any deeper, and lines that run across look thicker from above
  for (const { x, y, long, turn } of TUBES[step]!)
    bits.add("light", 0x4fffb4, x * size, y * size, 0, thick, long * size, deep, 0, 0, turn)
  const { leans } = STEPS[step]!
  const [sin, cos] = [Math.sin(leans) * size, Math.cos(leans) * size]
  for (const { x, y, color } of FACE)
    bits.add("light", color, x * cos - y * sin, x * sin + y * cos, 0, 0.028 * size, 0.022 * size, deep, 0, 0, leans)
}

/** The dance floor under the Dance Lounge: how many tiles there are across and deep, how far apart, and their colors behind glass. */
const TILES = { across: 9, deep: 6, apart: 0.14, wide: 0.12 }
const TILE_COLORS = [0xc01848, 0x36b052, 0xc4bf52, 0xa838cc, 0x36b0cc]
/** Those who dance there. */
const DANCERS = [
  { x: -0.33, z: -0.08 },
  { x: -0.07, z: -0.17 },
  { x: 0.25, z: -0.12 },
  { x: -0.19, z: 0.13 },
  { x: 0.08, z: 0.04 },
  { x: 0.32, z: 0.14 },
]
const DARK = 0x23234e

/** Its tiles, and dark dancers who hop from side to side, turn and wave. */
function danceFloor(bits: Bits, time: number, size: number) {
  const { across, deep, apart, wide } = TILES
  for (let i = 0; i < across; i++)
    for (let k = 0; k < deep; k++) {
      const [x, z] = [(i - (across - 1) / 2) * apart, (k - (deep - 1) / 2) * apart]
      const color = TILE_COLORS[tileColor(i, k, time)]!
      bits.add("light", color, x * size, 0.004 * size, z * size, wide * size, 0.006 * size, wide * size)
    }
  for (const [i, { x, z }] of DANCERS.entries()) {
    const beat = time * BEAT + i * 1.7
    const [side, hop] = [x + Math.sin(beat / 2) * 0.035, Math.abs(Math.sin(beat)) * 0.015]
    const turn = Math.sin(beat / 2 + i) * 0.6
    const part = (right: number, up: number, w: number, tall: number, tip = 0) => {
      const [dx, dz] = [Math.cos(turn) * right, -Math.sin(turn) * right]
      bits.add(
        "ball",
        DARK,
        (side + dx) * size,
        (hop + up) * size,
        (z + dz) * size,
        w * size,
        tall * size,
        w * size,
        0,
        turn,
        tip,
      )
    }
    part(0, 0.055, 0.09, 0.105)
    part(0, 0.108, 0.064, 0.056)
    for (const s of [-1, 1]) {
      const wave = 0.9 + Math.sin(beat + s * 1.2 + i) * 0.8
      part(s * (0.041 + Math.sin(wave) * 0.026), 0.075 - Math.cos(wave) * 0.026, 0.024, 0.068, s * wave)
    }
  }
}

const MOVING = { loudspeaker, fire, neonDancer, danceFloor }
export type MovingName = keyof typeof MOVING
export const isMoving = (name: string): name is MovingName => name in MOVING

/** Something that moves by itself: where it is, which way it is turned, and how large it is. */
export interface Moving extends Place {
  what: MovingName
  size: number
}

/** Adds all of them that a room has, as they are after so many seconds. */
export function addMoving(bits: Bits, all: readonly Moving[], time: number) {
  for (const each of all) MOVING[each.what](bits.from(each), time, each.size)
}
