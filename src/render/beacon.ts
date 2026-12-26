import * as THREE from "three"
import { flightAt, HATCH, LAUNCH_PAD, PACK_STATION, PLATE, plateAt, plateMiddle } from "../sim/beacon"
import type { Cast, Walker } from "../sim/cast"
import { FLIGHT, leverAt, shineAt, SWITCH } from "../sim/pose"
import { type Pieces, setLamp } from "./assets"
import { addJetpack, type Bits } from "./held"
import { during, type Offset } from "./poses"
import { ENLARGED } from "./roomParts"

// What moves on the Beacon, as in blender/rooms/beacon.py: the lens and the switch of its light, the hatch to that, and the launch pad.

/** For how long somebody has been doing this there, if anybody does. */
const timeAt = (all: Cast["all"], activity: string) =>
  all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith(`${activity} `))?.rest!.time

const Z = new THREE.Vector3(0, 0, 1)
/** Along the switch, and along the side with the hatch. */
const ACROSS = new THREE.Vector3(1, 0, 0).applyAxisAngle(new THREE.Vector3(0, 1, 0), (-25 * Math.PI) / 180)
const ALONG = new THREE.Vector3(-1, 0, -1).normalize()
/** How fast the lens turns, how far the lever goes and the hatch swings, in radians, and how many seconds the hatch takes. */
const [TURNS, THROWN, SWINGS, OPENS] = [0.45, 2.53, 1.5, 0.9]

const toHatch = (x: number, z: number) => Math.hypot(x - HATCH.x * ENLARGED, z - HATCH.z * ENLARGED)

/** Whether somebody is on the last stretches of the way in through the hatch, or on the first ones out or about to be. */
function isPassing({ rest, outing, fromX, fromZ, toX, toZ }: Walker) {
  const isForSwitch = outing!.hangout.key.startsWith("switch ")
  if (rest) return isForSwitch && rest.time > SWITCH.lasts - OPENS
  const next = toHatch(toX, toZ)
  return next < 0.05 || toHatch(fromX, fromZ) < 0.05 || (isForSwitch && next < 2)
}

/** Keeps the glare between the lamp and whoever looks, from wherever that is. */
function faceViewer(this: THREE.Object3D, _renderer: unknown, _scene: unknown, camera: THREE.Camera) {
  this.lookAt(camera.position)
  this.updateMatrixWorld()
}

/** Turns the lens, throws the switch, has the light shine as that says, opens the hatch and tips up the plate of the launch pad. */
export function moveBeacon({ lens, lever, hatch, plate, glare }: Pieces, time: number, all: Cast["all"]) {
  glare!.onBeforeRender = faceViewer
  glare!.frustumCulled = false // that is judged by where it was before
  const thrown = timeAt(all, "switch") ?? 0
  setLamp(shineAt(thrown))
  lens!.rotation.y = time * TURNS
  lever!.quaternion.setFromAxisAngle(ACROSS, -leverAt(thrown) * THROWN)
  plate!.quaternion.setFromAxisAngle(Z, -plateAt(timeAt(all, "fly") ?? 0))
  // The hatch takes its time, whoever comes and goes.
  const now = hatch!.userData as { open?: number; time?: number }
  const step = Math.max(0, time - (now.time ?? 0)) / OPENS
  const open = now.open ?? 0
  now.open = THREE.MathUtils.clamp(Number(all.some(isPassing)), open - step, open + step)
  now.time = time
  hatch!.quaternion.setFromAxisAngle(ALONG, THREE.MathUtils.smoothstep(now.open, 0, 1) * SWINGS)
}

/** Where the pistons are under the plate, from its middle, how far down their rods begin and how high up the floor is there. */
const PISTONS = { x: -0.36, z: 0.2, low: -0.06, floor: -0.22 }

/** Two pistons that push the plate up, and a cable that comes up with each. */
function pistons(bits: Bits, tipped: number) {
  const { x, z, low, floor } = PISTONS
  const high = Math.sin(tipped) * (PLATE.half - x) - 0.03
  for (const side of [-1, 1]) {
    bits.add("stick", 0xc6cad2, x * ENLARGED, low * ENLARGED, side * z * ENLARGED, 0.09, (high - low) * ENLARGED)
    const color = side < 0 ? 0x2b2a30 : 0x8a4a34
    const at = (k: number) => {
      const share = k / 7
      return {
        side: (x + 0.24 * (1 - share) ** 2) * ENLARGED,
        up: (floor + 0.02 + (high - floor - 0.02) * share ** 2) * ENLARGED,
        ahead: side * (z - 0.1 * (1 - share)) * ENLARGED,
      }
    }
    for (let k = 0; k < 7; k++) rod(bits, color, at(k), at(k + 1), 0.03)
  }
}

/** A straight stick from one place to another. */
function rod(
  bits: Bits,
  color: number,
  from: Required<Pick<Offset, "side" | "up" | "ahead">>,
  to: typeof from,
  thick: number,
) {
  const [side, up, ahead] = [to.side - from.side, to.up - from.up, to.ahead - from.ahead]
  const level = Math.hypot(side, ahead)
  const [long, lean] = [Math.hypot(level, up), Math.atan2(level, up)]
  bits.add("stick", color, from.side, from.up, from.ahead, thick, long, thick, lean, Math.atan2(side, ahead))
}

/** How many little clouds a second a flight leaves behind, and how many of them there are at once. */
const [PUFFS, LEFT] = [22, 28]

/** The lamps along the front and the back of the launch pad, from its middle: lamps() in blender/rooms/beacon.py. */
const LAMPS = [
  ...[-0.45, -0.27, -0.09, 0.09, 0.27, 0.45].map((x) => ({ x, z: 0.5 })),
  ...[-0.45, -0.3, 0.3, 0.45].map((x) => ({ x, z: -0.5 })),
]

/** The pad's lamps, which blink for a flight, the pistons that tip up its plate, the pack in its station, and the smoke. */
export function launchPad(bits: Bits, time: number, all: Cast["all"]) {
  const t = timeAt(all, "fly") ?? 0
  const { worn, fires, up, arrives, lands, hangs } = FLIGHT
  const isBusy = t > worn && t < lands + 0.5
  bits.from({ x: LAUNCH_PAD.x * ENLARGED, y: LAUNCH_PAD.y * ENLARGED, z: LAUNCH_PAD.z * ENLARGED, heading: 0 })
  for (const [i, { x, z }] of LAMPS.entries()) {
    const isLit = isBusy && (Math.floor(time * 2.5) + i) % 2 === 0
    bits.add("ball", isLit ? 0xff5a3c : 0xb3201c, x * ENLARGED, 0.035 * ENLARGED, z * ENLARGED, isLit ? 0.1 : 0.085)
  }
  const tipped = plateAt(t)
  pistons(bits, tipped)
  // Clouds that roll away over the plate while the flames blow down on it.
  const plate = plateMiddle(tipped)
  const tilt = new THREE.Quaternion().setFromAxisAngle(Z, -tipped)
  bits.from({ x: plate.x * ENLARGED, y: plate.y * ENLARGED, z: plate.z * ENLARGED, heading: 0, tilt })
  for (const [from, to] of [
    [fires, up - 0.4],
    [arrives + 0.9, lands + 0.1],
  ] as const)
    for (let k = 0; k < 12; k++) {
      const age = (t - from) / 1.3 - (k % 4) / 4
      const born = t - (age % 1) * 1.3
      if (age < 0 || born > to) continue
      const [share, way] = [age % 1, k * 2.4 + Math.floor(age)]
      const far = 0.12 + share * 0.62
      const [x, z] = [Math.sin(way) * far, Math.cos(way) * far]
      bits.add("ball", 0xf2f4f8, x, 0.07 + share * 0.12, z, during(share, -0.25, 1) * 0.26)
    }
  if (t <= worn || t >= hangs)
    addJetpack(bits, {
      x: PACK_STATION.x * ENLARGED,
      y: PACK_STATION.y * ENLARGED,
      z: PACK_STATION.z * ENLARGED,
      heading: 0,
    })
  // A trail of little clouds of all sizes, many a second, each where the pack was then, until it is down. It spreads and then thins out.
  for (let k = Math.floor(Math.min(t, lands) * PUFFS); k > t * PUFFS - LEFT; k--) {
    const share = (t * PUFFS - k) / LEFT
    if (k / PUFFS < up - 0.9) break
    const { x, y, z, heading } = flightAt(k / PUFFS)
    const spread = 0.05 + share * 0.12
    bits.from({ x: x * ENLARGED, y: y * ENLARGED, z: z * ENLARGED, heading })
    bits.add(
      "ball",
      0xf2f4f8,
      Math.sin(k * 2.4) * spread,
      -0.1 - share * 0.1 + Math.cos(k * 3.7) * spread,
      -0.3,
      during(share, -0.4, 1) * (0.17 + 0.06 * Math.sin(k * 5.3)),
    )
  }
}
