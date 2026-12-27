import { catalogEntry, isThing, type ThingType } from "./catalog"
import type { Play, PlaySpot, Thing } from "./layout"
import {
  type Hangout,
  islandPoints,
  type Plan,
  type Plans,
  type Point,
  type Point3,
  type Resident,
  sizeOf,
  type Step,
  type Visit,
} from "./plan"
import { GROUND } from "./plans/ground"
import { PARKS } from "./plans/parks"
import { PROPS } from "./plans/props"
import { SHORE } from "./plans/shore"
import { SNOW } from "./plans/snow"
import { baseOf, heightAt } from "./town"

export type { Direction, Gear, Hangout, Point3, Step } from "./plan"

/** What penguins do out on the island, following the rooms of the original game. */
const PLANS: Plans = { ...SNOW, ...PARKS, ...SHORE, ...PROPS, ...GROUND }

interface Tile {
  x: number
  z: number
}
/** The way to a point by something, from the open tile that penguins leave for it, by the points where they turn. */
type WayTo = (point: Tile, by: Thing | PlaySpot) => [Tile, ...Tile[]] | undefined

/**
 * Everything there is to do outdoors at these things and spots. A place is entered by the first of its ways in that
 * there is a way to, and left out when there is none.
 */
export function hangoutsAt(things: readonly (Thing | PlaySpot)[], wayTo: WayTo): Hangout[] {
  const hangouts: Hangout[] = []
  const met = new Map<string, number>()
  for (const thing of things) {
    const plan = PLANS[thing.type]
    if (!plan) continue
    const toIsland = islandPoints(thing, baseOf(thing))
    const way = wayIn(plan, thing, toIsland, wayTo)
    if (plan.ways.length > 0 && !way) continue
    const number = met.get(thing.type) ?? 0
    met.set(thing.type, number + 1)
    const keyOf = (visit: number) => `${thing.type}:${visit}${number > 0 ? `:${number}` : ""}`
    const place = plan.headcount && { name: `${thing.type}:${number}`, headcount: plan.headcount }
    const [door, ...turns] = way?.there ?? []
    const ground = ({ x, z }: Tile): Step => ({ x, y: heightAt(x, z), z })
    const ride = (at: Point): Plan => ({ at, ...plan.ride })
    const toHub = way ? way.points.map(ride) : []
    for (const [i, { way: there = [], doing, back = there.toReversed(), pet, trace }] of plan.visits.entries()) {
      const plans = way ? [...toHub, ...there, ...doing, ...back, ...toHub.toReversed()] : doing
      // Onto the ground of a place they walk; what they ride starts there.
      if (way?.edge.length) plans[0] = { at: way.points[0]! }
      const inside = plans.map((each) => toStep(each, toIsland, keyOf, thing))
      const steps = [
        ...turns.map(ground),
        ...inside,
        ...turns.toReversed().map(ground),
        ...(door ? [ground(door)] : []),
      ]
      const resident = pet && residentOf(keyOf(i), pet, plan.hub, plans, toIsland, turns.length)
      const left = trace && { kind: trace.kind, place: facing(trace.at, trace.look, toIsland) }
      hangouts.push({
        key: keyOf(i),
        place,
        door,
        steps,
        pets: pet !== undefined,
        pet: resident,
        trace: left,
        pace: plan.pace,
      })
    }
  }
  return hangouts
}

/** The first way into something that penguins can get to, with the points it goes by. */
function wayIn(
  { ways, hub }: NonNullable<Plans[keyof Plans]>,
  thing: Thing | PlaySpot,
  toIsland: ReturnType<typeof islandPoints>,
  wayTo: WayTo,
) {
  for (const { door, via } of ways) {
    const edge = door ? [edgeAt(thing.type, door)] : []
    const points = [...edge, ...via, hub]
    const there = wayTo(toIsland(points[0]!), thing)
    if (there) return { edge, points, there }
  }
  return undefined
}

/** The point on the edge of something's ground nearest to a point outside it. */
function edgeAt(type: ThingType | Play, [x, y, up]: Point): Point {
  const { width, depth } = isThing(type) ? catalogEntry(type) : { width: 0, depth: 0 }
  return [clamp(x, width / 2), clamp(y, depth / 2), up]
}

/**
 * The pet that lives by something to do, and at which steps of that it joins the penguin and leaves it: the first of
 * these plans is step `before`.
 */
function residentOf(
  key: string,
  { home, look, meet }: NonNullable<Visit["pet"]>,
  hub: Point,
  plans: Plan[],
  toIsland: ReturnType<typeof islandPoints>,
  before: number,
): Resident {
  const isThere = ({ at }: Plan) => at.join() === (meet ?? hub).join()
  return {
    key,
    home: facing(home, look, toIsland),
    meet: before + plans.findIndex(isThere),
    part: before + plans.findLastIndex(isThere),
  }
}

const clamp = (value: number, half: number) => Math.min(half, Math.max(-half, value))

/** A point, and the way from there to another. */
function facing(at: Point, look: Point, toIsland: ReturnType<typeof islandPoints>): Point3 & { heading: number } {
  const place = toIsland(at)
  return { ...place, heading: headingTo(place, toIsland(look)) }
}

function toStep(
  { at, normal, stay, ...how }: Plan,
  toIsland: ReturnType<typeof islandPoints>,
  keyOf: (visit: number) => string,
  thing: Thing | PlaySpot,
): Step {
  const size = sizeOf(thing)
  const step: Step = { ...toIsland(at), ...how }
  if (normal) {
    const [from, to] = [toIsland([0, 0]), toIsland(normal)]
    step.normal = { x: (to.x - from.x) / size, y: (to.y - from.y) / size, z: (to.z - from.z) / size }
  }
  if (!stay) return step
  const { look, pet, partner, company, lift, aim, aimUp, ...rest } = stay
  const { heading } = facing(at, look, toIsland)
  const stops = pet?.map(([to, slide]) => Object.assign(toIsland(to), { slide }))
  return {
    ...step,
    stay: {
      ...rest,
      aim: aim && aim * size,
      aimUp: aimUp && aimUp * size,
      heading,
      pet: stops,
      partner: partner === undefined ? undefined : keyOf(partner),
      company: company?.map(keyOf),
      lift: lift && "size" in thing ? thing : undefined,
    },
  }
}

const headingTo = (from: Point3, to: Point3) => Math.atan2(to.x - from.x, to.z - from.z)
