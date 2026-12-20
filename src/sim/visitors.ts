import type { Pose } from "./pose"
import { type Activity, activityEntry } from "./rooms"

/** A position in a room. `y` is the height. */
export interface Point {
  x: number
  y: number
  z: number
}

/** Somewhere in a room where a penguin can do one thing. */
export interface Spot extends Point {
  activity: Activity
  /** The direction to face there. */
  heading: number
  /** How large the furniture is, compared with the sizes in the scripts that made it. */
  scale: number
}

/** What a room's model says about itself. */
export interface RoomPlan {
  spots: Spot[]
  /** Where gliding begins: the gate of the rink, or the top of each sled run. */
  starts: Point[]
  /** The line penguins walk along. It starts out of sight, beyond the door. */
  aisle: Point[]
}

/** A corner on the way somewhere, and what to glide there for if not walking. */
interface Step extends Point {
  glide?: Activity | undefined
}

const WALKING_SPEED = 1.7
/** Seconds a penguin stays away between visits, at most. */
const LONGEST_BREAK = 12

/** One penguin in a room: on its way, busy at a spot, or waiting outside for its next visit. */
export class Visitor implements Point {
  x = 0
  y = 0
  z = 0
  heading = 0
  /** How far it has walked, for waddling in step with its speed. */
  walked = 0
  /** What it is doing now. Undefined while it is on its way, or outside. */
  activity: Activity | undefined
  /** Seconds since it started doing that, or set off. */
  busyFor = 0
  /** The spot it is at or heading for, which nobody else can use meanwhile. */
  spot: Spot | undefined
  /** What it will do after this, first things first. */
  todo: Activity[] = []
  route: Step[] = []
  /** Seconds until it comes in again, when it is outside. */
  away = 0

  get isOutside(): boolean {
    return !this.activity && this.route.length === 0
  }

  get pose(): Pose {
    const activity = this.activity ?? this.route[0]?.glide
    return activity ? activityEntry(activity).pose : "walk"
  }

  /** What it has with it, which it already carries on the way to the spot. */
  get item() {
    return this.spot && activityEntry(this.spot.activity).item
  }
}

/** The penguins in one room. They come in, follow a list of things to do, and leave again. */
export class Visitors {
  readonly all: Visitor[] = []
  readonly #plan: RoomPlan
  readonly #visits: readonly Activity[][]

  /** The room starts out busy: everyone is already doing something, except one who is just coming in. */
  constructor(plan: RoomPlan, visits: readonly Activity[][], count: number) {
    this.#plan = plan
    this.#visits = visits
    for (const spot of plan.spots)
      if (activityEntry(spot.activity).seconds === Infinity) this.all.push(settledAt(spot, 0))
    const newcomer = new Visitor()
    this.#goOutside(newcomer)
    newcomer.away = 0
    this.all.push(newcomer)
    for (let i = 1; i < count; i++) {
      const visit = pick(visits)
      const done = Math.floor(Math.random() * visit.length)
      const spot = this.#freeSpot(visit[done]!)
      if (!spot) continue
      const visitor = settledAt(spot, Math.random() * activityEntry(spot.activity).seconds)
      visitor.todo = visit.slice(done + 1)
      this.all.push(visitor)
    }
  }

  advance(seconds: number) {
    for (const visitor of this.all) {
      if (visitor.route.length > 0) this.#move(visitor, seconds)
      else if (visitor.activity) {
        visitor.busyFor += seconds
        if (visitor.busyFor >= activityEntry(visitor.activity).seconds) this.#next(visitor)
      } else {
        visitor.away -= seconds
        if (visitor.away > 0) continue
        visitor.todo = [...pick(this.#visits)]
        this.#next(visitor)
      }
    }
  }

  #move(visitor: Visitor, seconds: number) {
    visitor.busyFor += seconds
    let left = seconds
    while (left > 0 && visitor.route.length > 0) {
      const { x, y, z, glide } = visitor.route[0]!
      const dx = x - visitor.x
      const dy = y - visitor.y
      const dz = z - visitor.z
      const distance = Math.hypot(dx, dy, dz)
      const needed = distance / (glide ? activityEntry(glide).glide! : WALKING_SPEED)
      const share = needed <= left ? 1 : left / needed
      visitor.x += dx * share
      visitor.y += dy * share
      visitor.z += dz * share
      if (dx !== 0 || dz !== 0) visitor.heading = Math.atan2(dx, dz)
      if (!glide) visitor.walked += distance * share
      left -= needed
      if (share === 1) visitor.route.shift()
    }
    if (visitor.route.length > 0) return
    if (!visitor.spot) return this.#goOutside(visitor)
    visitor.activity = visitor.spot.activity
    visitor.heading = visitor.spot.heading
    visitor.busyFor = 0
  }

  /** Sends it to the next thing on its list that has a free spot, or home when there is none. */
  #next(visitor: Visitor) {
    const last = visitor.spot
    visitor.activity = undefined
    visitor.spot = undefined
    visitor.busyFor = 0
    while (visitor.todo.length > 0 && !visitor.spot) visitor.spot = this.#freeSpot(visitor.todo.shift()!, last)
    visitor.route = this.#route(visitor, last, visitor.spot)
  }

  /** The way to a spot, or out of the room. */
  #route(from: Point, last: Spot | undefined, to: Spot | undefined): Step[] {
    const { aisle, starts } = this.#plan
    const inside = last && activityEntry(last.activity).fenced ? last.activity : undefined
    const glide = to && activityEntry(to.activity).glide ? to.activity : undefined
    if (to && glide && glide === inside) return [{ ...to, glide }]
    const route: Step[] = []
    if (inside) {
      from = nearest(starts, from)
      route.push({ ...from, glide: inside })
    }
    const goal = to && glide ? nearest(starts, to) : to
    const first = aisle.indexOf(nearest(aisle, from))
    const end = goal ? aisle.indexOf(nearest(aisle, goal)) : 0
    route.push(...(first <= end ? aisle.slice(first, end + 1) : aisle.slice(end, first + 1).toReversed()))
    if (goal && goal !== to) route.push(goal)
    if (to) route.push({ ...to, glide })
    return route
  }

  #goOutside(visitor: Visitor) {
    const { x, y, z } = this.#plan.aisle[0]!
    Object.assign(visitor, { x, y, z, away: Math.random() * LONGEST_BREAK })
  }

  #freeSpot(activity: Activity, not?: Spot): Spot | undefined {
    const taken = new Set(this.all.map(({ spot }) => spot))
    const free = this.#plan.spots.filter((spot) => spot.activity === activity && spot !== not && !taken.has(spot))
    return free.length > 0 ? pick(free) : undefined
  }
}

function settledAt(spot: Spot, busyFor: number): Visitor {
  const { x, y, z, heading, activity } = spot
  return Object.assign(new Visitor(), { x, y, z, heading, activity, spot, busyFor })
}

function pick<T>(list: readonly T[]): T {
  return list[Math.floor(Math.random() * list.length)]!
}

/** Height counts three times, so that a place on the same floor is chosen over one right above or below. */
function nearest<T extends Point>(places: readonly T[], { x, y, z }: Point): T {
  const distance = (place: Point) => Math.hypot(place.x - x, (place.y - y) * 3, place.z - z)
  return places.reduce((best, place) => (distance(place) < distance(best) ? place : best))
}
