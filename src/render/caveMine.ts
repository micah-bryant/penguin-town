import { CHRISTMAS } from "../christmas"
import type { Cast } from "../sim/cast"
import { between, HELMET, WINCH, winched } from "../sim/pose"
import { type Pieces, setLamp } from "./assets"
import { addHelmet } from "./costumes"
import { addAmber, addHeld, addJackhammer, type Bits } from "./held"
import { ENLARGED, type Inside } from "./roomParts"

// What moves in the Cave Mine, as in blender/rooms/caveMine.py: helmets, tools in the earth, the winch, the mugs and the cart. All before
// the room is enlarged.

/** How high the flagstones are. */
const FLAG = 0.1
/** The trough, and where the helmets lie in it, the lowest first: to the right, up and ahead. So many that they lie in a heap
 * while most are being worn. */
const TROUGH = { x: -0.06, y: FLAG + 0.1, z: -0.98, heading: 0.07 }
const HELMETS = [
  [-0.3, 0.05, -0.05],
  [-0.1, 0.05, -0.045],
  [0.1, 0.05, -0.05],
  [0.3, 0.05, -0.045],
  [-0.21, 0.06, 0.06],
  [0.0, 0.065, 0.065],
  [0.21, 0.06, 0.06],
  [-0.2, 0.13, -0.03],
  [0.01, 0.135, -0.035],
  [0.22, 0.13, -0.03],
  [-0.1, 0.14, 0.06],
  [0.12, 0.14, 0.06],
  [0.0, 0.2, 0.01],
  [-0.31, 0.13, 0.05],
  [0.31, 0.13, 0.05],
  [-0.2, 0.2, 0.0],
  [0.2, 0.2, 0.01],
  [-0.1, 0.26, 0.01],
  [0.11, 0.26, 0.02],
] as const
/** How high a helmet on somebody's head is, in tiles. */
const ON_HEAD = 0.415
/** How far up the hook goes, how high its ring is over the foot of what hangs on it, and the wheel that the rope comes from. */
const HOOK = { x: 1.04, z: -0.72, rises: 0.85, ring: 0.54, wheel: 1.85 }
/** Where the cart stands, how far it rolls, and where the amber lies in it, the lowest first. */
const CART = { x: 2.22, z: 1.22, rolls: 1.5 }
const AMBER = [
  [-0.12, 0.31, -0.06],
  [0.1, 0.31, 0.07],
  [-0.1, 0.32, 0.08],
  [0.13, 0.31, -0.07],
  [0.0, 0.35, 0.0],
  [-0.15, 0.37, 0.01],
  [0.13, 0.37, 0.0],
  [0, 0.4, 0.05],
] as const

const isAt = (activity: string, { outing }: Cast["all"][number]) => outing?.hangout.key.startsWith(`${activity} `)

/** The helmets that nobody has, and those on their way between the trough and a head. */
function helmets(bits: Bits, all: Cast["all"]) {
  const { x, y, z, heading } = TROUGH
  const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
  const inTrough = (k: number) => {
    const [right, up, ahead] = HELMETS[k]!
    return {
      x: (x + right * cos + ahead * sin) * ENLARGED,
      y: (y + up) * ENLARGED,
      z: (z - right * sin + ahead * cos) * ENLARGED,
      heading: heading + Math.sin(k * 2.4) * 0.8,
    }
  }
  const moving = all.filter(
    (walker) =>
      isAt("helmet", walker) && walker.rest && walker.rest.time >= HELMET.takes && walker.rest.time < HELMET.there,
  )
  const worn = all.filter(({ outing }) => outing?.hangout.wears === "digger")
  const left = CHRISTMAS ? HELMETS.length : Math.max(0, HELMETS.length - worn.length - moving.length)
  for (let k = 0; k < left; k++) addHelmet(bits.from(inTrough(k)), 0)
  if (CHRISTMAS) return
  for (const { rest, toX, toY, toZ, heading: facing } of moving) {
    const there = inTrough(Math.min(left, HELMETS.length - 1))
    const share = between(rest!.time, HELMET.takes, HELMET.there)
    const up = rest!.pose === "putOn" ? share : 1 - share
    addHelmet(
      bits.from({
        x: there.x + (toX - there.x) * up,
        y: there.y + (toY + ON_HEAD - there.y) * Math.min(1, up * 1.6),
        z: there.z + (toZ - there.z) * up,
        heading: there.heading + (facing - there.heading) * up,
      }),
      0,
    )
  }
}

/** The shovels and jackhammers stand in the earth while nobody has them. */
function tools(bits: Bits, { all, places = [] }: Inside) {
  for (const { activity, ...place } of places) {
    if (activity !== "shovel" && activity !== "hammer") continue
    const isTaken = all.some(
      (walker) => isAt(activity, walker) && walker.rest && Math.hypot(walker.toX - place.x, walker.toZ - place.z) < 0.1,
    )
    if (isTaken) continue
    if (activity === "hammer") addJackhammer(bits, place, 0)
    else addHeld(bits, "shovel", 0, place)
  }
}

/** Adds all of it for those who are there. */
export function caveMineParts(bits: Bits, inside: Inside) {
  helmets(bits, inside.all)
  tools(bits, inside)
  const load = HOOK.rises * lifted(inside.all) + FLAG + HOOK.ring
  bits.from({ x: HOOK.x * ENLARGED, y: load * ENLARGED, z: HOOK.z * ENLARGED, heading: 0 })
  bits.add("stick", 0xc8322a, 0, 0, 0, 0.028, (HOOK.wheel - load) * ENLARGED)
  const { amber = 0, away = 0 } = inside.oreCart ?? {}
  const x = CART.x + away * CART.rolls
  for (const [k, [right, up, ahead]] of AMBER.slice(0, amber).entries())
    addAmber(bits, {
      x: (x + right) * ENLARGED,
      y: (FLAG + up) * ENLARGED,
      z: (CART.z + ahead) * ENLARGED,
      heading: k * 2.1,
    })
}

const lifted = (all: Cast["all"]) => {
  const winder = all.find(({ rest }) => rest?.pose === "crank")
  return winder ? winched(winder.rest!.time) : 0
}

/** Turns the crank, takes the load on the hook up and down, rolls the cart, and takes the mugs of those who drink off the table. */
export function moveCaveMine(pieces: Pieces, time: number, { all, oreCart }: Inside) {
  setLamp(1) // the light that falls in, which is made of the same as the light of a lamp
  pieces.beams!.castShadow = false
  const up = lifted(all)
  pieces.crank!.rotation.z = -up * WINCH.turns * Math.PI * 2
  pieces.hook!.position.y = (FLAG + HOOK.rises * up) * ENLARGED
  pieces.hook!.rotation.set(
    Math.sin(time * 1.7) * 0.05 * up,
    Math.sin(time * 0.6) * 0.5 * up,
    Math.cos(time * 1.3) * 0.05 * up,
  )
  pieces.oreCart!.position.x = (CART.x + (oreCart?.away ?? 0) * CART.rolls) * ENLARGED
  for (const mug of [pieces.mug0!, pieces.mug1!]) {
    const { x, z } = mug.position
    mug.visible = !all.some(
      (walker) => isAt("drink", walker) && walker.rest && Math.hypot(walker.toX - x, walker.toZ - z) < 0.62,
    )
  }
}
