import { CHRISTMAS } from "../christmas"
import { catalogEntry, isThing } from "./catalog"
import { beyondSnow } from "./coast"
import {
  at,
  AT_CHRISTMAS,
  BANKS,
  type Ground,
  ground,
  PLACED,
  type Play,
  PLAY_SPOTS,
  type PlaySpot,
  SQUARES,
  type Thing,
  WAYS,
} from "./layout"
import { distanceTo, type Footprint, inset, isInside, seenFrom, type Spot } from "./shapes"

/** What is there today and not always. */
const guests = CHRISTMAS ? AT_CHRISTMAS : []

/** Today's banks: one that a guest stands on is level ground, without its pines. */
const heaps = BANKS.filter(({ outline }) => !guests.some(({ x, z }) => isInside(outline, [x, z])))
const banks = heaps.map(({ outline }) => ground("bank", outline))

/** The ground that isn't plain snow, each piece over the ones before it. */
export const GROUNDS: readonly Ground[] = [...WAYS, ...SQUARES, ...banks]

/** How high the top of a bank is, and how far in from its outline that begins. */
export const BANK = { height: 0.13, slope: 0.28 }

/** How high each step up to a terrace is, and how far in from the one below. There are STEPS of them. */
export const STEP = { height: 0.05, depth: 0.15 }
const STEPS = 3

/** The outlines of the steps up to a terrace, the lowest first. */
export const stepsOf = (outline: readonly Spot[]) =>
  Array.from({ length: STEPS }, (_, k) => inset(outline, k * STEP.depth))

const terraces = SQUARES.filter(({ look }) => look === "terrace").flatMap(({ outline }) => stepsOf(outline))

/** The ground a thing takes: all of it in one piece, or a piece on each side of the way through it. */
function footprintsOf({ type, x, z, turn, size }: Thing): Footprint[] {
  const { width, depth, gap } = catalogEntry(type)
  if (gap === undefined) return [{ x, z, turn, width: width * size, depth: depth * size }]
  const side = (width - gap) / 2
  const angle = (turn * Math.PI) / 180
  return [-1, 1].map((to) => {
    const out = to * ((gap + side) / 2) * size
    return { x: x + out * Math.cos(angle), z: z - out * Math.sin(angle), turn, width: side * size, depth: depth * size }
  })
}

/** The ground of each thing that has been asked about, so that it is worked out only once. */
const footprints = new WeakMap<Thing, Footprint[]>()

/** How far a thing is from a point; 0 on the ground it takes. */
export function distanceFrom(thing: Thing, spot: Spot): number {
  let known = footprints.get(thing)
  if (!known) footprints.set(thing, (known = footprintsOf(thing)))
  let nearest = Infinity
  for (const footprint of known) nearest = Math.min(nearest, distanceTo(footprint, spot))
  return nearest
}

/** A wood of pines inside an outline, about `apart` from each other, none quite like the next, but always the same. */
function wood(outline: readonly Spot[], apart: number, [smallest, largest]: readonly [number, number]): Thing[] {
  const xs = outline.map(([x]) => x)
  const zs = outline.map(([, z]) => z)
  const [west, north] = [Math.min(...xs), Math.min(...zs)]
  const [wide, deep] = [Math.max(...xs) - west, Math.max(...zs) - north]
  let state = 1
  const luck = () => (state = (state * 48271) % 2147483647) / 2147483647 // the Park-Miller generator
  const pines: Thing[] = []
  for (let tries = (wide * deep * 14) / apart ** 2; tries > 0; tries--) {
    const spot: Spot = [west + luck() * wide, north + luck() * deep]
    const [turn, share] = [luck() * 360, luck()]
    if (!isInside(outline, spot) || pines.some(({ x, z }) => Math.hypot(x - spot[0], z - spot[1]) < apart)) continue
    pines.push(at("pineTree", ...spot, turn, smallest + (largest - smallest) * share))
  }
  return pines
}

/** Penguins walk up beside a slide in a bank, so no pine stands there. */
const hasLane = ({ type }: Thing) => catalogEntry(type).inBank

/** How far in front of a guest no tree stands, so that one sees it. */
const OUTLOOK = 3.5

/** Whether something would stand where a guest does, or is a tree that would hide it from the front. */
const makesWay = ({ type, x, z }: Thing) =>
  guests.some((guest) => {
    const { width, depth } = catalogEntry(guest.type)
    const [right, front] = seenFrom(guest, [x, z])
    const outlook = type === "pineTree" || type === "tallPine" ? OUTLOOK : 0
    return Math.abs(right) < width / 2 && front > -depth / 2 && front < depth / 2 + outlook
  })

const placed = [...PLACED.filter((thing) => !makesWay(thing)), ...guests]

/** Everything that stands on the island today. Pines are left out where they would touch something else, or the beach. */
export const TOWN: readonly Thing[] = [
  ...placed,
  ...heaps
    .flatMap(({ outline, apart = 1, sizes = [0.8, 1.35] }) => wood(outline, apart, sizes))
    .filter(
      (pine) =>
        !makesWay(pine) &&
        beyondSnow(pine.x, pine.z) < -pine.size &&
        placed.every((thing) => distanceFrom(thing, [pine.x, pine.z]) > pine.size * 0.65 + (hasLane(thing) ? 0.5 : 0)),
    ),
]

/**
 * How near the middle of a tile anything may be for penguins to have room there. They walk from the middle of one tile to
 * that of the next, so with a bit more than half a tile round each, nothing is close to the lines between either.
 */
const ELBOW_ROOM = 0.54
/** The same for something with a way through it, which only the tiles in the middle of that way are clear of. */
const GATE_ROOM = 0.34

/** How far strolling penguins keep from the middle of these, so as not to walk over what is made in the snow. */
const UNTRODDEN: Partial<Record<Play, number>> = { snowAngel: 0.75, snowball: 1.05 }

function hasRoom(x: number, z: number): boolean {
  if (beyondSnow(x, z) > -0.4 || isOnBank(x, z)) return false
  if (PLAY_SPOTS.some((spot) => Math.hypot(spot.x - x, spot.z - z) < (UNTRODDEN[spot.type] ?? 0))) return false
  return TOWN.every((thing) => {
    const { flat, gap, width, depth } = catalogEntry(thing.type)
    const reach = (thing.size * Math.hypot(width, depth)) / 2
    return (
      flat ||
      Math.hypot(thing.x - x, thing.z - z) > reach + ELBOW_ROOM || // the quick answer for nearly all of them
      distanceFrom(thing, [x, z]) > (gap === undefined ? ELBOW_ROOM : GATE_ROOM)
    )
  })
}

/** Every tile with room that penguins can walk to from the Town's square, as "x,z". */
function tilesAround(start: Spot): ReadonlySet<string> {
  const queue = [start]
  const found = new Set([String(start)])
  for (const [x, z] of queue)
    for (const next of [
      [x + 1, z],
      [x - 1, z],
      [x, z + 1],
      [x, z - 1],
    ] as const) {
      if (found.has(String(next)) || !hasRoom(...next)) continue
      found.add(String(next))
      queue.push(next)
    }
  return found
}

export const isOnBank = (x: number, z: number) => banks.some(({ outline }) => isInside(outline, [x, z]))

const OPEN = tilesAround([-6, 4])

/** Whether penguins walk on the tile whose middle is at a point: they can get there, and nothing is in the way. */
export const isOpen = (x: number, z: number) => OPEN.has(`${x},${z}`)

interface Point {
  x: number
  z: number
}
/** How near something may be to the middle of a penguin walking by. */
const BRUSH = 0.19
/** How far, in tiles, penguins go off the open tiles at the most to get to something. */
const DETOUR = 9

/** Whether penguins can walk straight from one point to another, clear of the banks and the sea and without touching these. */
function isClear(from: Point, to: Point, things: readonly Thing[]): boolean {
  const steps = Math.ceil(Math.hypot(to.x - from.x, to.z - from.z) / 0.1)
  for (let k = 0; k <= steps; k++) {
    const spot: Spot = [from.x + ((to.x - from.x) * k) / steps, from.z + ((to.z - from.z) * k) / steps]
    if (beyondSnow(...spot) > 0 || isOnBank(...spot) || things.some((thing) => distanceFrom(thing, spot) < BRUSH))
      return false
  }
  return true
}

/**
 * The shortest way for penguins to a point close beside something, where no tile is open: from the open tile
 * that they leave for it, round whatever is in between, by the points where they turn. Undefined if there is none.
 */
export function wayTo(to: Point, by: Thing | PlaySpot): [Point, ...Point[]] | undefined {
  const things = TOWN.filter(
    (thing) => thing !== by && !catalogEntry(thing.type).flat && distanceFrom(thing, [to.x, to.z]) < DETOUR,
  )
  // Its own ground too, unless they step onto that, as they do at a building or place.
  const own = "size" in by && catalogEntry(by.type).kind === "prop" ? by : undefined
  const isOff = ({ x, z }: Point) => !own || distanceFrom(own, [x, z]) > BRUSH / 2
  // From the point outward, over the corners of half tiles.
  interface Corner extends Point {
    next?: Corner
  }
  const queue: Corner[] = [{ x: to.x, z: to.z }]
  const seen = new Set<string>()
  for (const corner of queue) {
    if (corner.next && isOpen(corner.x, corner.z)) return straighten(corner, things)
    const [x, z] = [Math.round(corner.x * 2), Math.round(corner.z * 2)]
    const near = things.filter((thing) => distanceFrom(thing, [corner.x, corner.z]) < 1.5)
    for (const [dx, dz] of AROUND) {
      const step: Corner = { x: (x + dx) / 2, z: (z + dz) / 2, next: corner }
      const name = `${step.x},${step.z}`
      if (seen.has(name) || Math.hypot(step.x - to.x, step.z - to.z) > DETOUR) continue
      if (!isOff(step) || !isClear(corner, step, near)) continue
      seen.add(name)
      queue.push(step)
    }
  }
  return undefined
}

/** The eight corners of half tiles round one, the nearest first, and that itself. */
const AROUND = [
  [0, 0],
  [1, 0],
  [-1, 0],
  [0, 1],
  [0, -1],
  [1, 1],
  [1, -1],
  [-1, 1],
  [-1, -1],
] as const

/** Leaves out the corners of a way that penguins can walk straight past. The last one, where it leads, isn't in it. */
function straighten(first: Point & { next?: Point }, things: readonly Thing[]): [Point, ...Point[]] {
  const corners: Point[] = []
  for (let corner: (Point & { next?: Point }) | undefined = first; corner; corner = corner.next) corners.push(corner)
  const way: [Point, ...Point[]] = [corners[0]!]
  for (let k = 0; k < corners.length - 1;) {
    let next = corners.length - 1
    while (next > k + 1 && !isClear(corners[k]!, corners[next]!, things)) next--
    if (next < corners.length - 1) way.push(corners[next]!)
    k = next
  }
  return way.map(({ x, z }) => ({ x, z })) as [Point, ...Point[]]
}

/** Whether a point is on one of the ways or squares. */
export const isOnWay = (x: number, z: number) => [...WAYS, ...SQUARES].some(({ outline }) => isInside(outline, [x, z]))

/** How high the ground is at a point. */
export const heightAt = (x: number, z: number) =>
  isOnBank(x, z) ? BANK.height : terraces.filter((step) => isInside(step, [x, z])).length * STEP.height

/** How high the ground under a thing is, or what else it stands on. */
export const baseOf = (thing: Thing | PlaySpot) =>
  isThing(thing.type) && catalogEntry(thing.type).inBank ? 0 : ((thing as Thing).up ?? heightAt(thing.x, thing.z))
