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

/** How fast records turn, in radians a second. */
const RECORD = 3.4

/** A record that turns, with a sticker that is not quite in its middle and light in its grooves. */
function record(bits: Bits, time: number, size: number) {
  const turn = (time * RECORD) % (Math.PI * 2)
  const round = (color: number, wide: number, up: number, far = 0) =>
    bits.add(
      "glow",
      color,
      Math.sin(turn) * far * size,
      up * size,
      Math.cos(turn) * far * size,
      wide * size,
      0.02 * size,
    )
  round(0x17161c, 2, 0.01)
  for (const side of [-1, 1])
    bits.add(
      "light",
      0x4c4a58,
      0,
      0.022 * size,
      0,
      0.09 * size,
      0.004 * size,
      1.8 * size,
      0,
      0.6 * side + Math.sin(turn) * 0.04,
    )
  round(0x17161c, 0.9, 0.022)
  round(0xff9ade, 0.7, 0.03)
  round(0x7a3a92, 0.16, 0.044, 0.2)
  round(0xf4f2f8, 0.08, 0.044)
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

/** Where coals lie in a bed of embers: how far to the right of its middle and behind its front edge each is, and how large. */
const COALS = Array.from({ length: 34 }, (_, k) => ({
  side: Math.sin(k * 12.9) * 0.93,
  back: 0.1 + ((k * 0.618) % 1) * 1.25,
  wide: 0.13 + ((k * 0.37) % 1) * 0.07,
  starts: (k * 2.4) % (Math.PI * 2),
}))
const [EMBER, GLOWING, spark] = [new THREE.Color(0x7a1d10), new THREE.Color(0xffc04a), new THREE.Color()]

/** Coals that glow up and fade, each in its own time, in waves that run over all of them, and sparks that rise. */
function embers(bits: Bits, time: number, size: number) {
  for (const { side, back, wide, starts } of COALS) {
    const heat = 0.5 + 0.3 * Math.sin(time * 1.7 + starts) + 0.2 * Math.sin(time * 0.9 - side * 3 + back * 2)
    const color = spark.lerpColors(EMBER, GLOWING, heat).getHex()
    bits.add("light", color, side * size, 0.1 * size, -back * size, wide * size, 0.1 * size, wide * size, 0, starts)
  }
  for (const i of [0, 1, 2, 3]) {
    const t = (time * 0.45 + i / 4) % 1
    const each = 0.05 * size * Math.sin(Math.PI * t)
    const side = Math.sin(i * 2.3 + Math.floor(time * 0.45 + i / 4) * 1.9) * 0.7 + Math.sin(time * 2 + i) * 0.05
    bits.add("light", 0xffd070, side * size, (0.12 + t * 0.6) * size, -0.5 * size, each)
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
const TILES = { across: 11, deep: 9, apart: 0.2, wide: 0.172 }
const TILE_COLORS = [0xc01848, 0x36b052, 0xc4bf52, 0xa838cc, 0x36b0cc]
/** Those who dance there. */
const DANCERS = [
  { x: -0.52, z: -0.3 },
  { x: -0.1, z: -0.46 },
  { x: 0.4, z: -0.36 },
  { x: -0.3, z: 0.05 },
  { x: 0.15, z: -0.02 },
  { x: 0.58, z: 0.06 },
  { x: -0.62, z: 0.3 },
  { x: -0.02, z: 0.42 },
  { x: 0.36, z: 0.4 },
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
    const [side, hop] = [x + Math.sin(beat / 2) * 0.06, Math.abs(Math.sin(beat)) * 0.03]
    const turn = Math.sin(beat / 2 + i) * 0.6
    const part = (right: number, up: number, w: number, tall: number, tip = 0, ahead = 0) => {
      const [dx, dz] = [
        Math.cos(turn) * right + Math.sin(turn) * ahead,
        Math.cos(turn) * ahead - Math.sin(turn) * right,
      ]
      const [at, up_, to] = [(side + dx) * size, (hop + up) * size, (z + dz) * size]
      bits.add("ball", DARK, at, up_, to, w * size, tall * size, w * size, 0, turn, tip)
    }
    part(0, 0.085, 0.15, 0.17)
    part(0, 0.18, 0.105, 0.095)
    part(0, 0.175, 0.04, 0.026, 0, 0.055) // its beak
    for (const s of [-1, 1]) {
      const wave = 0.9 + Math.sin(beat + s * 1.2 + i) * 0.8
      part(s * (0.066 + Math.sin(wave) * 0.045), 0.125 - Math.cos(wave) * 0.045, 0.04, 0.12, s * wave)
      part(s * 0.035, 0.008, 0.055, 0.02, 0, 0.025)
    }
  }
}

/**
 * The sea behind the windows of the Underground Pool, in the sizes of its script and seen from the middle window: how far apart
 * these are, how far to either side it is out of sight, and how high up the crab walks below them, and upside down above.
 */
const SEA = { apart: 1.2, ends: 2.15, floor: -0.36, ceiling: 0.3 }
/** What passes, one after the other: which way, how high up, and how long after the last one's turn. */
const PASSES = [
  { who: crab, way: -1, up: SEA.floor, after: 0 },
  { who: fish, way: -1, up: 0.14, after: 7 },
  { who: crab, way: 1, up: SEA.ceiling, after: 2 },
  { who: fish, way: 1, up: -0.16, after: 10 },
] as const
/** How long each turn is, how far they get in a second, and how long the crab stops at the middle window and looks in. */
const [TURN, SPEED, LOOKS] = [27, 0.5, 3]
/** How large the crab and the fish are, as they fill most of a window, and how thick, so that they fit between its glass and the rocks. */
const [LARGE, THICK] = [1.45, 0.75]
/** When it is there, which is what the first picture shows. */
const AT_WINDOW = SEA.ends / SPEED
/** How fast bubbles rise, when they come up after somebody is at a window, how high up they are out of sight, and at which moment of
 * each turn some more come up by themselves. */
const BUBBLES = { rise: 0.32, after: [0.3, 0.75, 1.1], top: 0.62, alone: 21 }

/** Adds a part in its own sizes: how far to the right, up and ahead it is, how large, and how far it is tipped to its left. */
type Part = (
  form: "ball" | "cone",
  color: number,
  at: readonly [side: number, up: number, ahead: number],
  size: readonly [wide: number, high: number, deep: number],
  tip?: number,
) => void

/** Red, with its eyes on stalks. It walks sideways, and blinks when it stands still. */
function crab(part: Part, walked: number, stands: number) {
  const [red, dark, light] = [0xd8222a, 0xa3141c, 0xee4a44]
  const bob = Math.abs(Math.sin(walked * 24)) * 0.008
  for (const side of [-1, 1]) {
    for (const [i, out] of [0.2, 0.235, 0.25].entries()) {
      // From the body up to a knee, and down to where it stands.
      const step = Math.sin(walked * 24 + i * 2.1 + (side > 0 ? Math.PI : 0))
      const foot = [side * (out + step * 0.018), Math.max(0, Math.cos(walked * 24 + i * 2.1)) * 0.02] as const
      const knee = [side * (out - 0.045), 0.15 - i * 0.022 + bob] as const
      for (const [[x, y], [toX, toY], thick] of [
        [[side * 0.09, 0.085 + bob], knee, 0.032],
        [knee, foot, 0.024],
      ] as const) {
        const long = Math.hypot(toX - x, toY - y) + 0.02
        const tip = Math.atan2(x - toX, toY - y)
        part("ball", i === 1 ? red : dark, [(x + toX) / 2, (y + toY) / 2, 0.03 - i * 0.04], [thick, long, thick], tip)
      }
    }
    // Its claws, held before it.
    part("ball", red, [side * 0.105, 0.075 + bob, 0.075], [0.09, 0.05, 0.05], side * 0.5)
    part("ball", light, [side * 0.075, 0.048 + bob, 0.105], [0.115, 0.075, 0.06], side * -0.15)
    part("cone", light, [side * 0.035, 0.055 + bob, 0.115], [0.04, 0.06, 0.03], side * 1.15)
    part("cone", red, [side * 0.04, 0.033 + bob, 0.115], [0.03, 0.05, 0.025], side * 1.6)
    part("ball", red, [side * 0.04, 0.185 + bob, 0.03], [0.022, 0.07, 0.022], side * -0.12)
    const isBlinking = stands > 0 && (stands * 0.9) % 1 > 0.86
    part("ball", isBlinking ? light : 0xffffff, [side * 0.046, 0.222 + bob, 0.035], [0.056, 0.056, 0.05])
    if (!isBlinking) part("ball", 0x14161c, [side * 0.044, 0.222 + bob, 0.06], [0.02, 0.022, 0.012])
  }
  part("ball", red, [0, 0.1 + bob, 0], [0.27, 0.15, 0.16])
  part("ball", light, [0, 0.128 + bob, 0.008], [0.2, 0.1, 0.13])
  for (const side of [-1, 1]) part("ball", dark, [side * 0.02, 0.125 + bob, 0.072], [0.012, 0.06, 0.012], side * 0.15)
}

/** Yellow, with dark specks. It looks to its right, and beats its tail. */
function fish(part: Part, swum: number) {
  const [yellow, light, dark] = [0xf4bd2a, 0xffd95a, 0xc98a12]
  const beat = Math.sin(swum * 18)
  part("ball", yellow, [0, 0, 0], [0.38, 0.165, 0.1])
  part("ball", yellow, [0.11, -0.005, 0], [0.24, 0.125, 0.085], 0.1)
  part("ball", light, [0.02, 0.03, 0.012], [0.28, 0.1, 0.085])
  part("ball", yellow, [-0.17, 0.002, beat * 0.012], [0.16, 0.07, 0.05])
  for (const side of [-1, 1]) {
    part("cone", yellow, [-0.215, side * 0.008, beat * 0.025], [0.075, 0.13, 0.02], Math.PI / 2 - side * 0.55)
    part("cone", dark, [-0.245, side * 0.028, beat * 0.03 + 0.008], [0.012, 0.075, 0.012], Math.PI / 2 - side * 0.5)
  }
  part("cone", light, [-0.02, 0.06, 0], [0.13, 0.085, 0.02], 0.5)
  part("cone", light, [0.0, -0.06, 0.02], [0.07, 0.08, 0.02], Math.PI - 0.5 + beat * 0.12)
  part("cone", dark, [0.05, -0.02, 0.05], [0.05, 0.085, 0.014], 1.9 + beat * 0.25)
  part("ball", 0xffffff, [0.125, 0.04, 0.034], [0.055, 0.055, 0.03])
  part("ball", 0x14161c, [0.135, 0.042, 0.049], [0.02, 0.022, 0.012])
  part("ball", dark, [0.19, -0.022, 0.026], [0.06, 0.01, 0.02], 0.2)
  for (const [x, y] of [
    [-0.08, 0.01],
    [-0.04, 0.035],
    [-0.12, 0.025],
    [-0.03, -0.015],
    [0.015, 0.02],
  ] as const)
    part("ball", dark, [x, y, 0.047], [0.011, 0.014, 0.006], 0.5)
}

/** A bubble that has come up from `start` for so many seconds, with light on it. The `k`th of a few sways in its own way. */
function bubble(bits: Bits, size: number, x: number, start: number, age: number, k: number) {
  const high = start + age * BUBBLES.rise
  if (age < 0 || high > BUBBLES.top) return
  const side = x + Math.sin(age * 5 + k) * 0.018
  const wide = Math.min(1, age / 0.3) * (0.05 + Math.min(age, 1.5) * 0.03)
  bits.add("ball", 0xb4dcf6, side * size, high * size, 0.05 * size, wide * size)
  // prettier-ignore
  bits.add("ball", 0xffffff, (side - wide * 0.2) * size, (high + wide * 0.2) * size, (0.05 + wide * 0.4) * size, wide * 0.3 * size)
}

/** Now and then a crab walks or a fish swims past all three windows, and bubbles rise from it, or by themselves at one of them. */
function seaLife(bits: Bits, time: number, size: number) {
  const now = time + AT_WINDOW + LOOKS / 6
  const turn = Math.floor(now / TURN)
  const { who, way, up, after } = PASSES[turn % PASSES.length]!
  for (const [k, later] of BUBBLES.after.entries()) {
    const window = ((turn % 3) - 1) * SEA.apart
    bubble(bits, size, window + (k - 1) * 0.05, SEA.floor - 0.1, (now % TURN) - BUBBLES.alone - later, k)
  }
  const t = (now % TURN) - after
  if (t < 0) return
  const looks = who === crab ? LOOKS : 0
  const stands = Math.min(looks, Math.max(0, t - AT_WINDOW))
  const gone = (t - stands) * SPEED
  /** Upside down it is turned around, and a fish that swims to the left is seen from its other side. */
  const over = up === SEA.ceiling ? -1 : 1
  const mirror = who === fish ? way : over
  const x = (gone - SEA.ends) * way
  if (gone < 2 * SEA.ends)
    who(
      (form, color, [side, high, ahead], [wide, tall, deep], tip = 0) => {
        const turned = over < 0 ? tip + Math.PI : mirror < 0 ? -tip : tip
        // prettier-ignore
        bits.add(form, color, (x + side * mirror * LARGE) * size, (up + high * over * LARGE) * size, ahead * THICK * size, wide * LARGE * size, tall * LARGE * size, deep * THICK * size, 0, 0, turned)
      },
      gone,
      stands,
    )
  if (over < 0) return // they would rise right through it
  // From the crab while it looks in, and from the fish at each window.
  const from = who === crab ? [0] : [-SEA.apart, 0, SEA.apart]
  for (const [i, window] of from.entries())
    for (const [k, later] of BUBBLES.after.entries()) {
      if (who === fish && k !== i) continue // one at each
      const start = up + (who === crab ? 0.24 * LARGE : 0.02)
      const mouth = who === fish ? 0.2 * LARGE + later * SPEED : (k - 1) * 0.05
      bubble(bits, size, (window + mouth) * way, start, t - (SEA.ends + window) / SPEED - later, k)
    }
}

/** What goes round in a tank of juice, seen from its foot in the sizes of its script: slices and ice, and bubbles that rise. */
function juicer(bits: Bits, time: number, size: number) {
  for (let k = 0; k < 5; k++) {
    const [turn, up] = [time * 1.5 + k * 1.26, 0.045 + 0.028 * (k % 3) + Math.sin(time * 1.3 + k * 2) * 0.01]
    const [x, z] = [Math.sin(turn) * 0.053 * size, Math.cos(turn) * 0.053 * size]
    if (k % 2) bits.add("box", 0xe8f8fc, x, up * size, z, 0.022 * size, 0.022 * size, 0.022 * size, k, turn, 0.5)
    else bits.add("stick", 0xffc23a, x, up * size, z, 0.042 * size, 0.006 * size, 0.042 * size, Math.PI / 2, turn)
  }
  for (let k = 0; k < 4; k++) {
    const share = (time * 0.45 + k / 4) % 1
    const [x, z] = [Math.sin(k * 2.4) * 0.03 * size, Math.cos(k * 2.4) * 0.03 * size]
    bits.add("ball", 0xffffff, x, (0.01 + share * 0.105) * size, z, 0.011 * size * Math.sin(Math.PI * share) ** 0.5)
  }
}

/** Steam: how many puffs there are, and how long one takes to rise, in seconds. */
const STEAM = { puffs: 6, lasts: 3.2 }

/** Round puffs that rise one after the other with room between them, sway, swell and are gone at the top, as over a full cup. */
function steam(bits: Bits, time: number, size: number) {
  for (let k = 0; k < STEAM.puffs; k++) {
    const up = (time / STEAM.lasts + k / STEAM.puffs) % 1
    const wide = 0.14 * size * Math.sin(Math.PI * up ** 0.7)
    bits.add("ball", 0xf6efe9, Math.sin(up * 8 + k) * 0.07 * (0.3 + up) * size, up * size, 0, wide)
  }
}

/** Bubbles that rise from foam one after the other, sway, and are gone before they get far. The mark is where they come loose. */
function suds(bits: Bits, time: number, size: number) {
  for (let k = 0; k < 7; k++) {
    const up = (time * (0.16 + (k % 3) * 0.03) + k * 0.618) % 1
    const wide = (0.045 + (k % 3) * 0.022) * size * Math.min(1, up * 6, (1 - up) * 12)
    const [side, ahead] = [Math.sin(k * 2.4) * 0.3 + Math.sin(time * 0.9 + k * 2) * 0.05, Math.cos(k * 2.4) * 0.16]
    const [x, y, z] = [side * size, up * 0.8 * size, ahead * size]
    bits.add("ball", 0xc4ecfb, x, y, z, wide)
    bits.add("light", 0xffffff, x - wide * 0.14, y + wide * 0.25, z + wide * 0.34, wide * 0.24)
  }
}

/** The colors of what is on screens: of lines, and paler where they are newest. */
const TEAL = [0x46d8cc, 0xc8fff6] as const
const YELLOW = [0xffdf52, 0xfffbd8] as const
const RED = [0xff5a50, 0xffd0cc] as const
type Shades = readonly [line: number, newest: number]
/** How deep anything on a screen is. */
const FLAT = 0.006

/** Bars side by side on a screen, which rise and sink. The mark is in the middle of their feet, and they are a third as high as wide. */
const bars =
  ([color, pale]: Shades) =>
  (bits: Bits, time: number, size: number) => {
    const count = 12
    const wide = size / count
    for (let k = 0; k < count; k++) {
      const share = 0.5 + 0.28 * Math.sin(time * 1.1 + k * 1.9) + 0.18 * Math.sin(time * 1.7 - k * 0.7)
      const [side, high] = [(k + 0.5 - count / 2) * wide, share * size * 0.33]
      bits.add("light", color, side, high / 2, 0, wide * 0.68, high, FLAT)
      bits.add("light", pale, side, high, 0.001, wide * 0.68, size * 0.012, FLAT)
    }
  }

/** A line on a screen through points that `up` gives for each share of the way across. */
function lineOn(bits: Bits, color: number, size: number, thick: number, up: (share: number) => number, count = 16) {
  for (let k = 0; k < count; k++) {
    const [low, high] = [up(k / count) * size, up((k + 1) / count) * size]
    const [side, long] = [((k + 0.5) / count - 0.5) * size, Math.hypot(size / count, high - low)]
    const lean = Math.atan2(high - low, size / count)
    bits.add("light", color, side, (low + high) / 2, 0, long + thick * 0.5, thick, FLAT, 0, 0, lean)
  }
}

/** Waves that run across a screen, around the mark. */
const wave =
  ([color]: Shades, often = 3) =>
  (bits: Bits, time: number, size: number) =>
    lineOn(bits, color, size, size * 0.022, (share) => {
      const [turn, swells] = [share * often * Math.PI * 2 - time * 2.2, 0.075 + 0.05 * Math.sin(share * 4 - time * 0.9)]
      return Math.sin(turn) * swells + Math.sin(turn * 2.3) * 0.02
    })

/** How high a beat is at each share of the way across. */
const beat = (share: number) => {
  const t = (share * 3) % 1
  return t > 0.4 && t < 0.72 ? Math.sin((t - 0.4) * 39) * 0.3 * (1 - (t - 0.4) * 2) : 0
}

/** A beat that a dot draws on its way across a screen, with a level stretch before the line of the last round. */
const blip =
  ([color, pale]: Shades) =>
  (bits: Bits, time: number, size: number) => {
    const at = (time * 0.32) % 1
    const isGap = (share: number) => share > at && share < at + 0.12
    lineOn(bits, color, size, size * 0.03, (share) => (isGap(share) ? beat(at) : beat(share)), 24)
    bits.add(
      "light",
      pale,
      (at - 0.5) * size,
      beat(at) * size,
      0.003,
      size * 0.07,
      size * 0.07,
      FLAT,
      0,
      0,
      Math.PI / 4,
    )
  }

/** A bar that fills a strip from its left end, more and less. */
const level =
  ([color, pale]: Shades) =>
  (bits: Bits, time: number, size: number) => {
    const share = 0.62 + 0.2 * Math.sin(time * 0.8) + 0.1 * Math.sin(time * 2.1)
    bits.add("light", color, ((share - 1) / 2) * size, 0, 0, share * size, size * 0.14, FLAT)
    bits.add("light", pale, (share - 0.5) * size, 0, 0.001, size * 0.02, size * 0.14, FLAT)
  }

/** Where something is that goes to and fro between -1 and 1 as evenly as a ball. */
const toAndFro = (turns: number) => Math.abs((((turns % 2) + 2) % 2) - 1) * 2 - 1

/** An old game: two paddles and a ball between them, which they never miss. */
function paddles(bits: Bits, time: number, size: number) {
  const [x, y] = [toAndFro(time * 0.55), toAndFro(time * 0.37 + 0.3)]
  for (let k = -2; k <= 2; k++) bits.add("light", 0x3f7f78, 0, k * size * 0.15, 0, size * 0.02, size * 0.08, FLAT)
  bits.add("light", 0xf4fffc, x * size * 0.41, y * size * 0.3, 0.001, size * 0.06, size * 0.06, FLAT)
  for (const side of [-1, 1]) {
    // Each follows the ball the more closely the nearer that is.
    const up = y * (0.55 + 0.45 * Math.max(0, x * side))
    bits.add("light", 0x8ff2e6, side * size * 0.46, up * size * 0.27, 0, size * 0.035, size * 0.2, FLAT)
  }
}

/** A gear with eight teeth on a screen, turned so far, with a hole. */
function gear(bits: Bits, colors: readonly [number, number], x: number, y: number, wide: number, turn: number) {
  for (let k = 0; k < 4; k++)
    bits.add("light", colors[0], x, y, 0, wide, wide * 0.2, FLAT, 0, 0, turn + (k * Math.PI) / 4)
  for (const k of [0, 1])
    bits.add("light", colors[0], x, y, 0.001, wide * 0.62, wide * 0.62, FLAT, 0, 0, turn + k * 0.785)
  bits.add("light", colors[1], x, y, 0.002, wide * 0.24, wide * 0.24, FLAT, 0, 0, turn)
}

/** A game at an arcade machine: gears that turn each other, over a belt that carries nuts to a box. */
function gearsGame(bits: Bits, time: number, size: number) {
  const turn = time * 0.9
  gear(bits, [0xc8832c, 0xf0dca8], -0.21 * size, 0.12 * size, 0.36 * size, turn)
  gear(bits, [0x4f8fb4, 0xf0dca8], 0.1 * size, 0.17 * size, 0.28 * size, -turn * 1.29 + 0.4)
  gear(bits, [0x9a6a3c, 0xf0dca8], 0.29 * size, 0.0, 0.22 * size, turn * 1.64)
  const [wide, thick] = [0.84 * size, 0.035 * size]
  bits.add("light", 0x6a5a4c, -0.04 * size, -0.25 * size, 0, wide, thick, FLAT)
  bits.add("light", 0x3f78a0, 0.39 * size, -0.29 * size, 0, 0.14 * size, 0.14 * size, FLAT)
  for (let k = 0; k < 4; k++) {
    const t = (time * 0.13 + k / 4) % 1
    const falls = Math.max(0, t - 0.88) / 0.12
    const [x, y] = [(-0.42 + t * 0.82) * size, (-0.205 - falls * 0.08) * size]
    const each = 0.055 * size * Math.min(1, t * 12, (1 - t) * 40)
    for (const i of [0, 1]) bits.add("light", 0x7f8a96, x, y, 0.001, each, each, FLAT, 0, 0, i * 0.785 + falls * 2)
    bits.add("light", 0xf0dca8, x, y, 0.002, each * 0.4, each * 0.4, FLAT)
  }
}

/** The way over the ice, as tiles from the lower left corner. */
const ICE_WAY = [
  [0, 0], [1, 0], [2, 0], [2, 1], [1, 1], [0, 1], [0, 2], [0, 3], [1, 3], [1, 2], [2, 2], [3, 2], [3, 1], [3, 0], [4, 0], [5, 0], [5, 1], [4, 1], [4, 2], [4, 3], [5, 3],
] as const // prettier-ignore

/** Another one: somebody hops over the ice, which melts behind it, until it is at the flag. */
function iceGame(bits: Bits, time: number, size: number) {
  const steps = (time * 1.1) % (ICE_WAY.length + 2)
  const on = Math.min(ICE_WAY.length - 1, Math.floor(steps))
  const next = ICE_WAY[Math.min(ICE_WAY.length - 1, on + 1)]!
  const share = Math.min(1, Math.max(0, (steps - on) * 2 - 1))
  const each = 0.152 * size
  const at = ([i, k]: readonly [number, number]) => [(i - 2.5) * each, (k - 1.5) * each - 0.06 * size] as const
  const gone = new Set(ICE_WAY.slice(0, on).map(([i, k]) => i * 4 + k))
  for (let i = 0; i < 6; i++)
    for (let k = 0; k < 4; k++) {
      const color = gone.has(i * 4 + k) ? 0x3f8fd0 : (i + k) % 2 ? 0xf6fcff : 0xe2f4fd
      bits.add("light", color, ...at([i, k]), 0, each * 0.9, each * 0.9, FLAT)
    }
  const [flagX, flagY] = at([5, 3])
  bits.add("light", 0x4a4a68, flagX - each * 0.2, flagY + each * 0.15, 0.001, each * 0.1, each * 0.9, FLAT)
  bits.add("light", 0x38a858, flagX + each * 0.1, flagY + each * 0.4, 0.001, each * 0.5, each * 0.36, FLAT)
  const [from, to] = [at(ICE_WAY[on]!), at(next)]
  const [x, y] = [from[0] + (to[0] - from[0]) * share, from[1] + (to[1] - from[1]) * share]
  const up = y + each * (0.1 + share * (1 - share) * 1.2)
  bits.add("light", 0xe0484c, x, up, 0.002, each * 0.62, each * 0.72, FLAT)
  bits.add("light", 0xffffff, x, up - each * 0.1, 0.003, each * 0.36, each * 0.42, FLAT)
  bits.add("light", 0xffa62e, x, up + each * 0.14, 0.004, each * 0.24, each * 0.12, FLAT)
}

/** How far to the side the rocket is when it shoots for the n-th time. */
const shotFrom = (n: number) => Math.sin(n * 2.4) * 0.2

/** And one on a round screen: a rocket that shoots at what goes to and fro over it, among stars. */
function rocketGame(bits: Bits, time: number, size: number) {
  for (let k = 0; k < 16; k++) {
    const t = (time * (0.05 + (k % 3) * 0.02) + k * 0.618) % 1
    const y = 0.42 - t * 0.84
    const x = Math.sin(k * 2.4) * Math.sqrt(Math.max(0, 0.2 - y * y)) * 0.95
    const each = (0.012 + (k % 3) * 0.006) * size
    bits.add("light", k % 4 ? 0xd8ecff : 0xffe28a, x * size, y * size, 0, each, each, FLAT, 0, 0, Math.PI / 4)
  }
  // Each shot starts where the rocket is, and meets one that goes across just then.
  const [lasts, rises] = [2.6, 0.9]
  const [round, t] = [Math.floor(time / lasts), time % lasts]
  const glide = THREE.MathUtils.smoothstep(t, rises + 0.2, lasts - 0.1)
  const x = shotFrom(round) + (shotFrom(round + 1) - shotFrom(round)) * glide
  const row = 0.24
  const enemy = shotFrom(round) + (t - rises) * 0.12
  const shown = t < rises ? Math.min(1, t * 4) : Math.max(0, 1 - (t - rises) * 3)
  const wide = (0.15 * shown + (t > rises ? 0.2 * (1 - shown) * shown * 4 : 0)) * size
  if (wide > 0) {
    bits.add("light", 0x58c878, enemy * size, row * size, 0.001, wide, wide * 0.42, FLAT)
    bits.add("light", 0xe04a5a, enemy * size, (row + 0.03) * size, 0.002, wide * 0.5, wide * 0.42, FLAT)
  }
  if (t < rises)
    bits.add(
      "light",
      0xfff2a0,
      shotFrom(round) * size,
      (-0.2 + (t / rises) * 0.42) * size,
      0.001,
      0.018 * size,
      0.06 * size,
      FLAT,
    )
  bits.add("light", 0xf2f4f8, x * size, -0.27 * size, 0.002, 0.075 * size, 0.17 * size, FLAT)
  bits.add("light", 0xd83a44, x * size, -0.175 * size, 0.002, 0.053 * size, 0.053 * size, FLAT, 0, 0, Math.PI / 4)
  bits.add("light", 0xd83a44, x * size, -0.33 * size, 0.001, 0.17 * size, 0.05 * size, FLAT)
  const burns = 0.06 + Math.sin(time * 9) * 0.012
  bits.add("light", 0xffa62e, x * size, (-0.36 - burns / 2) * size, 0.001, 0.045 * size, burns * size, FLAT)
}

/** Streaks that run down a fall of water from the mark at its top, as far as its size, faster and faster, and foam where it ends. */
function waterfall(bits: Bits, time: number, size: number) {
  for (let k = 0; k < 15; k++) {
    const t = (time * (0.42 + (k % 4) * 0.035) + k * 0.381) % 1
    const [fallen, fades] = [t ** 1.5, Math.min(1, t * 6, (1 - t) * 6)]
    const side = Math.sin(k * 2.4) * 0.08 * size
    const [wide, long] = [(0.007 + (k % 3) * 0.003) * size * fades, (0.07 + t * 0.12) * size * fades]
    bits.add(
      "light",
      [0xe4fbff, 0x8fdcf2, 0x2f9fc8][k % 3]!,
      side,
      -fallen * size * 0.96,
      k * 0.0008,
      wide,
      long,
      0.012,
    )
  }
  for (let k = 0; k < 9; k++) {
    const t = (time * 0.7 + k * 0.618) % 1
    const wide = 0.075 * size * Math.sin(Math.PI * t)
    const [side, out] = [Math.sin(k * 2.4) * (0.06 + t * 0.05), 0.01 + ((k * 0.37) % 1) * 0.04 + t * 0.02]
    bits.add("ball", k % 3 ? 0xf4fdff : 0xc4effa, side * size, (t * 0.035 - 1) * size, out * size, wide, wide * 0.8)
  }
}

/** Flakes that drift down to the mark from as high up as its size, and sway. */
function snowfall(bits: Bits, time: number, size: number) {
  for (let k = 0; k < 22; k++) {
    const t = (time * (0.09 + (k % 3) * 0.02) + k * 0.618) % 1
    const side = Math.sin(k * 2.4) * 0.22 + Math.sin(time * 0.8 + k) * 0.025
    const wide = (0.016 + (k % 4) * 0.004) * size * Math.min(1, t * 8, (1 - t) * 8)
    bits.add("ball", 0xffffff, side * size, (1 - t) * size, Math.cos(k * 1.7) * 0.06 * size, wide)
  }
}

/** Dust that sinks and glitters in a cone of light, seen from the middle of where that falls: so long up to where it comes from, as far
 * across there as a quarter of that. Up is along the light. */
function glitter(bits: Bits, time: number, size: number) {
  for (let k = 0; k < 34; k++) {
    const t = (time * (0.018 + (k % 5) * 0.004) + k * 0.618) % 1
    const [far, turn] = [Math.sqrt((k * 0.382) % 1) * (0.36 - 0.26 * (1 - t)), k * 2.4 + time * 0.07]
    const wide = (0.008 + (k % 4) * 0.003) * size * Math.max(0.12, Math.sin(time * (1.1 + (k % 7) * 0.23) + k * 1.9))
    const [side, ahead] = [Math.sin(turn) * far * size, Math.cos(turn) * far * 0.6 * size]
    const color = k % 3 ? 0xffe98a : 0xfffbe0
    bits.add("light", color, side, (1 - t) * size, ahead, wide, wide, wide, 0, 0.6, Math.PI / 4)
  }
}

/** Jets of water: how far ahead one lands for every bit it falls, how it rises first and then falls, and how thick it is. */
const SPOUT = { reaches: 1.35, rises: 1.35, thick: 1 }
const TRICKLE = { reaches: 0.17, rises: 0.42, thick: 0.3 }
/** How many pieces a jet is drawn in, and how many waves of light a second run down it. */
const [PIECES, RUNS] = [20, 1.8]
/** Rings on the water where it lands: how many there are, how long one takes to widen, and how far it gets. */
const RINGS = { count: 3, lasts: 2.4, wide: 0.42, dashes: 14 }
/** How far ahead of the mouth and over it the water is after a share of its way, and what color it has when a wave of light is there. */
const jetAt = ({ reaches, rises }: typeof SPOUT, t: number) => ({
  ahead: t * reaches,
  up: rises * t - (1 + rises) * t * t,
})
const [WATER, WATER_LIGHT, FOAMS] = [new THREE.Color(0x22b2e8), new THREE.Color(0xa6ecff), 0xe4faff]

/** A jet of water that leaves a mouth so high over the water, falls into it in a bow and splashes, with rings that widen there. */
const jet = (shape: typeof SPOUT) => (bits: Bits, time: number, size: number) => {
  const thickness = shape.thick * size
  for (let k = 0; k < PIECES; k++) {
    const [from, to] = [jetAt(shape, k / PIECES), jetAt(shape, (k + 1) / PIECES)]
    const [ahead, up] = [to.ahead - from.ahead, to.up - from.up]
    const shine = 0.5 + 0.5 * Math.sin((k / 9 - time * RUNS) * Math.PI * 2)
    const wide = (0.13 + 0.05 * (k / PIECES) + 0.02 * shine) * thickness
    const long = Math.hypot(ahead, up) * size + 0.03 * thickness
    const color = spark.lerpColors(WATER, WATER_LIGHT, shine * 0.6).getHex()
    bits.add("stick", color, 0, from.up * size, from.ahead * size, wide, long, wide, Math.atan2(ahead, up))
  }
  const lands = shape.reaches * size
  for (let k = 0; k < RINGS.count; k++) {
    const t = (time / RINGS.lasts + k / RINGS.count) % 1
    const [far, thick] = [(0.1 + t * RINGS.wide) * thickness, 0.045 * thickness * (1 - t)]
    for (let i = 0; i < RINGS.dashes; i++) {
      const turn = (i / RINGS.dashes) * Math.PI * 2
      const long = ((far * Math.PI * 2) / RINGS.dashes) * 1.08
      const [side, ahead] = [Math.sin(turn) * far, lands + Math.cos(turn) * far]
      bits.add("light", 0xb8f0fc, side, 0.015 * thickness - size, ahead, long, 0.006 * thickness, thick, 0, turn)
    }
  }
  for (let k = 0; k < 7; k++) {
    const t = (time * 1.7 + k / 7) % 1
    const [turn, far] = [k * 2.4 + Math.floor(time * 1.7 + k / 7), t * 0.3 * thickness]
    const up = (0.9 * t * (1 - t) + 0.03) * thickness - size
    bits.add("ball", FOAMS, Math.sin(turn) * far, up, lands + Math.cos(turn) * far, 0.075 * thickness * (1 - t * 0.6))
  }
}

/** The colors of fire, water and snow that the glow over the incense has in turn, and for how many seconds. */
const INCENSE = { colors: [0xff6a2a, 0x36a8f0, 0xb4c4e0].map((color) => new THREE.Color(color)), lasts: 7 }
/** How many puffs of smoke there are over it, and how long one takes to rise. */
const SMOKE = { puffs: 18, lasts: 6 }

/** A soft glow that goes slowly from one color to the next, and thin smoke that rises through it and curls. */
function incense(bits: Bits, time: number, size: number) {
  const turn = time / INCENSE.lasts
  const [from, to] = [0, 1].map((k) => INCENSE.colors[(Math.floor(turn) + k) % INCENSE.colors.length]!) as [
    THREE.Color,
    THREE.Color,
  ]
  const color = spark.lerpColors(from, to, THREE.MathUtils.smoothstep(turn % 1, 0.6, 1)).getHex()
  const dim = spark.multiplyScalar(0.17).getHex()
  bits.add("flare", dim, 0, 0.27 * size, 0.02, 0.36 * size, 0.52 * size)
  bits.add("flare", dim, 0, 0.15 * size, 0.04, 0.3 * size, 0.28 * size)
  bits.add("glow", color, 0, 0.004 * size, 0, 0.2 * size, 0.004 * size)
  for (let k = 0; k < SMOKE.puffs; k++) {
    const up = (time / SMOKE.lasts + k / SMOKE.puffs) % 1
    const side = Math.sin(up * 9 - time * 0.6) * 0.07 * up
    const wide = (0.04 + 0.1 * up) * size * Math.sin(Math.PI * up ** 0.7)
    bits.add("flare", dim, side * size, (0.02 + up * 0.6) * size, 0.03, wide, wide * 1.6)
  }
}

const breath = ({ x, z }: Readonly<Place>, time: number) =>
  1 + 0.06 * Math.sin(time * 1.3 + x * 5) + 0.03 * Math.sin(time * 3.1 + z * 7)

/** The light around a lantern, which breathes a little. */
function lampGlow(bits: Bits, time: number, size: number) {
  bits.add("flare", 0x4a3012, 0, 0, 0, size * 1.9 * breath(bits.origin, time))
}

/** And the flame of one with clear glass. */
function lampFlame(bits: Bits, time: number, size: number) {
  const tall = 0.32 * size * breath(bits.origin, time * 2)
  bits.add("flame", 0xffb52e, 0, 0, 0, 0.2 * size, tall, 0.2 * size)
}

/** A drop that gathers at the mark now and then, falls as far as its size, and makes a ring on the floor. */
function drip(bits: Bits, time: number, size: number) {
  const [every, hangs, falls] = [7, 2.2, 0.62]
  const t = (time + Math.abs(bits.origin.x) * 2) % every
  if (t < hangs) return bits.add("ball", 0xbfe0f7, 0, -0.01, 0, 0.035 * (t / hangs))
  const fallen = (t - hangs) / falls
  if (fallen < 1) return bits.add("ball", 0xbfe0f7, 0, -size * fallen ** 2, 0, 0.032, 0.05)
  const ring = (t - hangs - falls) / 0.8
  if (ring < 1) bits.add("splash", 0xc4dcf0, 0, 0.012 - size, 0, 0.3 * ring ** 0.5 * (1 - ring ** 4))
}

/** Blobs that rise in the warm oil of a lava lamp, as high as its size, and sink again, each in its own time. */
function lavaLamp(bits: Bits, time: number, size: number) {
  for (let i = 0; i < 5; i++) {
    const up = 0.5 - 0.5 * Math.cos(time * (0.16 + 0.03 * i) + i * 2.1)
    const wide = size * (0.2 - 0.09 * up) * (1 - 0.12 * i)
    const side = Math.sin(time * 0.3 + i * 2.6) * size * 0.05 * (1 - up)
    // Stretched on their way, and round where they turn.
    const long = 1.05 + 0.5 * Math.sin(Math.PI * up)
    bits.add("ball", i % 2 ? 0xffb0e8 : 0xff7ad0, side, (0.06 + up * 0.86) * size, size * 0.09, wide, wide * long)
  }
}

/** How long what is on television takes, and when its hero slips, in seconds: when those who watch laugh (`laugh` in poses.ts). Then
 * a sheet of color wipes over the screen, and at `cuts`, behind that, it begins again. */
const SHOW = { lasts: 12, slips: 7.4, lies: 8.2, rises: 10.8, stands: 11.2, cuts: 11.5, wipes: 0.35 }

/** A cartoon on a screen as high as its size, in which a penguin strolls over the ice, slips and sees stars. */
function cartoon(bits: Bits, time: number, size: number) {
  const t = ((time + SHOW.lasts - SHOW.cuts) % SHOW.lasts) - SHOW.lasts + SHOW.cuts
  let layer = 0
  const next = () => ++layer * 0.0015
  const flat = (color: number, x: number, y: number, w: number, h: number, tip = 0) =>
    bits.add("light", color, x * size, y * size, next(), w * size, h * size, 0.001, 0, 0, tip)
  const round = (color: number, x: number, y: number, w: number, h = w) =>
    bits.add("glow", color, x * size, y * size, next(), w * size, 0.001, h * size, Math.PI / 2)
  round(0xfff0a8, 0.66, 0.27, 0.2)
  for (const [i, y] of [0.33, 0.22].entries()) round(0xe8f6ff, Math.sin(time * 0.1 + i * 2.4) * 0.6 - 0.1, y, 0.34, 0.1)
  round(0xb9d8f4, -0.5, -0.24, 0.8, 0.5)
  round(0xcfe5f8, 0.4, -0.26, 0.95, 0.4)
  flat(0xf6fbff, 0, -0.37, 1.94, 0.26)
  round(0x8fd4f2, 0.2, -0.36, 0.72, 0.11)
  const share = (from: number, to: number) => THREE.MathUtils.smoothstep(t, from, to)
  const fallen = share(SHOW.slips, SHOW.lies) - share(SHOW.rises, SHOW.stands)
  const x = -0.72 + 0.8 * Math.min(1, t / SHOW.slips) + 0.42 * share(SHOW.slips, 9.4)
  const y = -0.32 + Math.abs(Math.sin(t * 5)) * 0.03 * (1 - fallen) + Math.sin(Math.PI * fallen) * 0.2
  const turn = fallen * 1.5 + Math.sin(t * 5) * 0.08 * (1 - fallen)
  /** Part of the hero, seen from its feet. */
  const part = (color: number, right: number, up: number, w: number, h: number) => {
    const lying = Math.abs(Math.sin(turn))
    const [wide, high] = [w + (h - w) * lying, h + (w - h) * lying]
    const [sin, cos] = [Math.sin(turn), Math.cos(turn)]
    round(color, x + right * cos - up * sin, y + right * sin + up * cos, wide, high)
  }
  for (const side of [-1, 1]) part(0xf09a22, side * 0.07, 0.01, 0.12, 0.05)
  part(0x3a62c8, 0, 0.21, 0.3, 0.42)
  part(0xffffff, 0.03, 0.15, 0.2, 0.26)
  for (const side of [-0.02, 0.08]) {
    part(0xffffff, side, 0.32, 0.075, 0.1)
    part(0x15161c, side + 0.012, 0.315, 0.03, 0.05)
  }
  part(0xf09a22, 0.06, 0.255, 0.13, 0.055)
  part(0xe0413a, 0, 0.42, 0.13, 0.08)
  if (fallen > 0.9)
    for (let k = 0; k < 4; k++) {
      const a = time * 4 + (k * Math.PI) / 2
      flat(0xffd93a, x - 0.36 + Math.cos(a) * 0.14, y + 0.2 + Math.sin(a) * 0.05, 0.045, 0.045, a)
    }
  const [from, to] = [0, SHOW.wipes].map((late) =>
    THREE.MathUtils.clamp(((time % SHOW.lasts) - SHOW.cuts - late) / SHOW.wipes + 1, 0, 1),
  ) as [number, number]
  if (from > to) flat(0x7d45b5, (from + to - 1) * 0.965, 0, (from - to) * 1.93, 1)
}

/** How far a ball of mirrors turns in a second, for the light it throws too. */
export const MIRROR_BALL = 0.3
/** The spots of its light: how steeply each falls, and which way at first. */
const GLINTS = Array.from({ length: 11 }, (_, k) => ({ falls: 1 + ((k * 0.618) % 1) * 0.4, starts: k * 2.4 }))

/** Faint spots of light on the floor, which wander round below a ball of mirrors. */
function mirrorLight(bits: Bits, time: number, size: number) {
  for (const [k, { falls, starts }] of GLINTS.entries()) {
    const far = bits.origin.y / Math.tan(falls)
    const turn = starts + time * MIRROR_BALL
    const [side, ahead] = [Math.sin(turn) * far, Math.cos(turn) * far]
    const long = 0.2 * size
    const color = [0x3a3040, 0x283a40, 0x3c3626][k % 3]!
    bits.add("flare", color, side, 0.035 - bits.origin.y, ahead, long, long / Math.sin(falls), 1, -Math.PI / 2, turn)
  }
}

const MOVING = {
  loudspeaker,
  lavaLamp,
  cartoon,
  mirrorLight,
  record,
  fire,
  embers,
  neonDancer,
  danceFloor,
  seaLife,
  juicer,
  steam,
  suds,
  incense,
  barsTeal: bars(TEAL),
  barsYellow: bars(YELLOW),
  waveTeal: wave(TEAL),
  swellTeal: wave(TEAL, 1.5),
  waveYellow: wave(YELLOW),
  waveRed: wave(RED, 2),
  blipYellow: blip(YELLOW),
  levelRed: level(RED),
  paddles,
  gearsGame,
  iceGame,
  rocketGame,
  waterfall,
  snowfall,
  glitter,
  spout: jet(SPOUT),
  trickle: jet(TRICKLE),
  lampGlow,
  lampFlame,
  drip,
}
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
