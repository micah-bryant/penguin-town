import type { Rest, Walker } from "./cast"
import { currentStep } from "./cast"
import type { Hangout, Point3 } from "./plan"

// The guided tour: a guide with a flag waits by the booth until some guests are there, leads them round the island in a
// line, stops where there is something to see, and brings them back.

/** These are plain numbers, tuned by eye. */
export const TOUR = {
  /** How many guests it takes, and how long the guide waits for more, in seconds. */
  guests: 3,
  waits: 8,
  /** How far they walk behind each other, in tiles, and how fast. */
  apart: 0.8,
  speed: 0.95,
  /** How long they stop to look at something, and for how much of that, at its end, the guests clap. */
  stops: 9,
  claps: 2.5,
  /** How near somebody else may be before the guide, how much farther off for it to go on, and how long it waits for that. */
  room: 0.75,
  more: 0.4,
  patience: 10,
}

/** The way of the tour: the tiles it goes by, and at which of them it stops, to look at what. */
export interface Route {
  tiles: Point3[]
  stops: Map<number, { x: number; z: number }>
}

/** Somebody on the tour, with how far that one was from where the line begins. */
interface Member {
  walker: Walker
  from: Point3
  before: number
}

export class Tour {
  readonly #route: Route
  /** The guide first. Nobody, while there is no tour. */
  #line: Member[] = []
  /** How far the guide has come along the route, from less than 0 while it is still by the booth. */
  #along = 0
  /** For how long they still look at something, and at what. */
  #looking = 0
  #sight: { x: number; z: number } | undefined
  /** For how long somebody has been in the way. */
  #held = 0

  constructor(route: Route) {
    this.#route = route
  }

  get isOut(): boolean {
    return this.#line.length > 0
  }

  advance(seconds: number, walkers: readonly Walker[]) {
    if (this.#route.tiles.length === 0) return
    if (!this.isOut) this.#setOut(walkers)
    if (!this.isOut) return
    if (this.#looking > 0) this.#looking -= seconds
    else {
      this.#held = this.#isFree(walkers) ? 0 : this.#held + seconds
      if (this.#held === 0 || this.#held > TOUR.patience) this.#walk(seconds)
    }
    for (const [i, member] of this.#line.entries()) this.#place(member, i)
    if (this.#along >= this.#route.tiles.length - 1) this.#end()
  }

  /** Those who wait by the booth leave once there are enough of them, the nearest right behind the guide. */
  #setOut(walkers: readonly Walker[]) {
    // Whoever is just getting there comes along.
    if (walkers.some(({ rest, outing }) => !rest && outing && outing.step >= 0 && isTour(outing.hangout))) return
    const waiting = walkers.filter((walker) => walker.rest && currentStep(walker)?.stay?.tour)
    const guide = waiting.find((walker) => currentStep(walker)!.stay!.tour === "guide")
    const guests = waiting.filter((walker) => walker !== guide)
    if (!guide || guide.rest!.time < TOUR.waits || guests.length < TOUR.guests) return
    const [first] = this.#route.tiles as [Point3]
    const far = ({ toX, toZ }: Walker) => Math.hypot(first.x - toX, first.z - toZ)
    this.#line = [guide, ...guests.toSorted((a, b) => far(a) - far(b))].map((walker) => {
      walker.rest!.seconds = Infinity
      return { walker, from: { x: walker.toX, y: walker.toY, z: walker.toZ }, before: far(walker) }
    })
    this.#along = -Math.max(...this.#line.map(({ before }, i) => before - i * TOUR.apart)) // so that nobody has to catch up
    this.#held = 0
  }

  #walk(seconds: number) {
    const before = Math.floor(this.#along)
    this.#along += TOUR.speed * seconds
    const tile = Math.floor(this.#along)
    this.#sight = tile > before ? this.#route.stops.get(tile) : undefined
    if (this.#sight) this.#looking = TOUR.stops
  }

  /** Whether nobody else is right before the guide. */
  #isFree(walkers: readonly Walker[]): boolean {
    const { walker: guide } = this.#line[0]!
    const room = TOUR.room + (this.#held > 0 ? TOUR.more : 0) // or it would stop and go by turns behind somebody slower
    const [x, z] = [Math.sin(guide.heading), Math.cos(guide.heading)]
    return !walkers.some((other) => {
      if (this.#line.some(({ walker }) => walker === other)) return false
      const [dx, dz] = [
        other.fromX + (other.toX - other.fromX) * other.progress - guide.toX,
        other.fromZ + (other.toZ - other.fromZ) * other.progress - guide.toZ,
      ]
      const isPassing = !other.rest && Math.cos(other.heading - guide.heading) < -0.9
      return !isPassing && Math.hypot(dx, dz) < room && dx * x + dz * z > 0
    })
  }

  /** Puts one of them where it is by now: still at its place by the booth, on the way to the line, or in it. */
  #place({ walker, from, before }: Member, i: number) {
    const { tiles } = this.#route
    const along = Math.max(-before, this.#along - i * TOUR.apart)
    const k = Math.floor(along)
    const [a, b] = along < 0 ? [from, tiles[0]!] : [tiles[k]!, tiles[k + 1] ?? tiles[k]!]
    const share = along < 0 ? 1 + along / before : along - k
    const [x, z] = [a.x + (b.x - a.x) * share, a.z + (b.z - a.z) * share]
    const isWalking = Math.hypot(x - walker.toX, z - walker.toZ) > 1e-6
    walker.walked += Math.hypot(x - walker.toX, z - walker.toZ)
    walker.fromX = walker.toX = x
    walker.fromZ = walker.toZ = z
    walker.fromY = walker.toY = a.y + (b.y - a.y) * share
    const rest = walker.rest!
    const sight = this.#looking > 0 ? this.#sight : undefined
    if (sight) {
      walker.heading = Math.atan2(sight.x - x, sight.z - z)
      const isClapping = this.#looking < TOUR.claps
      pose(rest, i === 0 ? "guide" : isClapping ? "applaud" : "stand")
    } else if (isWalking) {
      walker.heading = Math.atan2(b.x - a.x, b.z - a.z)
      pose(rest, i === 0 ? "lead" : "walk")
      rest.time = walker.walked
    } else pose(rest, i === 0 ? "guide" : "stand")
  }

  /** Back by the booth they stroll on, each from the tile it is nearest to. */
  #end() {
    for (const [i, { walker }] of this.#line.entries()) {
      const { x, y, z } =
        this.#route.tiles[Math.max(0, Math.ceil(this.#along - i * TOUR.apart))] ?? this.#route.tiles.at(-1)!
      Object.assign(walker, { toX: x, toY: y, toZ: z, progress: 0, rest: undefined, outing: undefined })
      walker.length = Math.max(0.01, Math.hypot(x - walker.fromX, z - walker.fromZ))
    }
    this.#line = []
  }
}

/** Whether something to do is to go on the tour. */
export const isTour = ({ steps }: Hangout) => steps.some(({ stay }) => stay?.tour !== undefined)

/** Changes what one of them does, which then starts at its beginning. */
function pose(rest: Rest, to: Rest["pose"]) {
  if (rest.pose !== to) Object.assign(rest, { pose: to, time: 0 })
}

/** How much harder than a way or a pavement it is to walk on snow, and right past where others are busy. */
const HARD = { snow: 3, busy: 12 }

/** What the island is like for a tour. */
interface Ground {
  isOpen: (x: number, z: number) => boolean
  isOnWay: (x: number, z: number) => boolean
  heightAt: (x: number, z: number) => number
  /** Where penguins are busy with something else. */
  busy: readonly { x: number; z: number }[]
  /** How far the tiles go from the middle of the island, to every side. */
  reach: number
}

/** Finds the way of a tour by these tiles, along ways and pavements where it can, and past those who are busy. */
export function tourBy(
  places: readonly { at: readonly [x: number, z: number]; sight?: { x: number; z: number } | undefined }[],
  { isOpen, isOnWay, heightAt, busy, reach }: Ground,
): Route {
  const across = 2 * reach + 1
  /** How hard each tile is to walk on, a whole number, or 0 where nobody can go. */
  const costs = Uint8Array.from({ length: across ** 2 }, (_, i) => {
    const [x, z] = [(i % across) - reach, Math.floor(i / across) - reach]
    return isOpen(x, z) ? (isOnWay(x, z) ? 1 : HARD.snow) : 0
  })
  const indexOf = ([x, z]: Tile) => (Math.round(z) + reach) * across + Math.round(x) + reach
  for (const { x, z } of busy)
    for (const [dx, dz] of [[0, 0], ...BESIDE] as const)
      if (costs[indexOf([x + dx, z + dz])]! > 0) costs[indexOf([x + dx, z + dz])] = HARD.busy
  const [start] = places
  if (!start) return { tiles: [], stops: new Map() }
  const way = [indexOf(start.at)]
  const stops: Route["stops"] = new Map()
  for (const { at, sight } of places.slice(1)) {
    way.push(...wayBetween(way.at(-1)!, indexOf(at), costs, across))
    if (sight) stops.set(way.length - 1, sight)
  }
  const tiles = way.map((i) => {
    const [x, z] = [(i % across) - reach, Math.floor(i / across) - reach]
    return { x, y: heightAt(x, z), z }
  })
  return { tiles, stops }
}

type Tile = readonly [x: number, z: number]

/** The easiest way from one tile to another, without the first, in rows of tiles that are so many `across`. */
function wayBetween(from: number, to: number, costs: Uint8Array, across: number): number[] {
  // From the goal back to the start, the tiles that are easiest to get to first.
  const next = new Map<number, number>()
  const totals = new Map([[to, 0]])
  const queues = [[to]]
  for (let total = 0; total < queues.length && (totals.get(from) ?? Infinity) >= total; total++)
    for (const tile of queues[total] ?? []) {
      if (totals.get(tile)! < total) continue // there is an easier way to it
      for (const other of [tile + 1, tile - 1, tile + across, tile - across]) {
        const sum = total + costs[tile]!
        if (!costs[other] || sum >= (totals.get(other) ?? Infinity)) continue
        totals.set(other, sum)
        next.set(other, tile)
        const queue = (queues[sum] ??= [])
        queue.push(other)
      }
    }
  const way: number[] = []
  for (let tile = next.get(from); tile !== undefined; tile = next.get(tile)) way.push(tile)
  return way
}

const BESIDE = [
  [1, 0],
  [0, 1],
  [-1, 0],
  [0, -1],
] as const
