import { ahead, Cast, keepRight, PET_DISTANCE, pick, standingAt, type Walker } from "./cast"
import { PET_COLORS, petAt, type PetHome } from "./pets"
import type { Hangout, Point3, Resident, Stay, Step } from "./plan"
import { type Activity, activityEntry, type RoomEntry } from "./rooms"

/** Somewhere in a room where a penguin can do one thing. */
export interface Spot extends Point3 {
  activity: Activity
  /** The direction to face there. */
  heading: number
  /** How large the furniture is, compared with the sizes in the scripts that made it. */
  scale: number
}

/** What a room's model says about itself. */
export interface RoomPlan {
  spots: Spot[]
  /** The line penguins walk along. It starts out of sight, beyond the door. */
  aisle: Point3[]
  /** Where pets live. */
  pets: PetHome[]
}

/** What goes on in a room. */
type Rules = Pick<RoomEntry, "visits" | "order" | "headcount" | "sellsPets">

/** What a room's model marks for pets: the homes of those that stay there, wander about and race, and the round for that. */
export const PET_MARKS = ["petHome", "petFloor", "petRacer", "petRound"]

const WALKING_SPEED = 1.7
/** Seconds a penguin stays away between visits, at most. */
const LONGEST_BREAK = 25
/** The middle of a table, seen from the seat beside it, in the sizes of the scripts in blender/rooms. */
const TO_TABLE = { ahead: 0.3, up: 0.17 }
/** How far to the right of the aisle penguins walk, so that those who meet get past each other. */
const ASIDE = 0.13
/** How far the targets in the Dance Lounge are from where penguins throw at them. */
const THROW_DISTANCE = 2.6

/** The penguins in one room. They come in, follow a list of things to do, and leave again. */
export class Visitors extends Cast {
  readonly #plan: RoomPlan
  readonly #room: Rules
  /** The spot each is at or heading for, which nobody else can use meanwhile. */
  readonly #spots = new Map<Walker, Spot>()
  /** What each will do after this, first things first. */
  readonly #todo = new Map<Walker, Activity[]>()

  /** The room starts out busy: everyone is already doing something or away, except one who is just coming in. */
  constructor(plan: RoomPlan, room: Rules) {
    super()
    this.#plan = plan
    this.#room = room
    const first = Math.floor(Math.random() * PET_COLORS) // so that others are on the play floor each time
    for (const [i, home] of plan.pets.entries())
      this.residents.set(`pet ${i}`, petAt(home, (first + i) % PET_COLORS, home))
    for (const spot of plan.spots) if (activityEntry(spot.activity).seconds === Infinity) this.#settle(spot)
    const [least, most] = room.headcount
    const inside = least + Math.floor(Math.random() * (most - least + 1))
    for (let i = 1; i < most; i++) {
      if (i >= inside || !this.#start()) this.all.push(this.atStep(this.#away([]), 0, WALKING_SPEED))
    }
    const { x, y, z } = plan.aisle[0]!
    const newcomer = standingAt(x, y, z, 0, WALKING_SPEED)
    this.all.push(newcomer)
    this.#visit(newcomer)
  }

  /** Puts a new penguin halfway through a visit, if there is a free spot for that. */
  #start(): boolean {
    const starts = this.#room.visits.flatMap((visit) =>
      visit.flatMap((activity, k) => {
        const spot = this.#freeSpot(activity)
        return spot ? [{ spot, todo: visit.slice(k + 1) }] : []
      }),
    )
    if (starts.length === 0) return false
    const { spot, todo } = pick(starts)
    this.#todo.set(this.#settle(spot), todo)
    return true
  }

  override advance(seconds: number) {
    for (const walker of this.all) keepRight(walker, walker.rest ? 0 : ASIDE, seconds)
    super.advance(seconds)
    for (const walker of this.all) if (isAway(walker)) walker.pet = undefined // it comes back without
  }

  /** Somebody comes in early when it gets too quiet. */
  protected override everySecond() {
    const [least, most] = this.#room.headcount
    const away = this.all.filter(isAway)
    const breaks = away.map(({ rest }) => rest!)
    if (most - breaks.length < least) breaks[0]!.seconds = breaks[0]!.time
  }

  /** Everyone in a room is always out to do something. */
  protected decide() {}

  /** Goes to the next thing on its list that has a free spot, then on a break, and after that comes for another visit. */
  protected finish(walker: Walker) {
    const spot = this.#spots.get(walker)
    if (!spot) return this.#visit(walker)
    if (spot.activity === "order" && this.#room.sellsPets) {
      const { heading } = walker
      const behind = ahead({ x: walker.toX, y: walker.toY, z: walker.toZ }, heading, -PET_DISTANCE)
      walker.pet ??= petAt({ ...behind, heading }, Math.floor(Math.random() * PET_COLORS))
    }
    this.#next(walker)
  }

  #visit(walker: Walker) {
    this.#todo.set(walker, [...pick(this.#room.visits)])
    this.#next(walker)
  }

  #next(walker: Walker) {
    const last = this.#spots.get(walker)
    const todo = this.#todo.get(walker) ?? []
    this.#spots.delete(walker)
    let spot: Spot | undefined
    while (todo.length > 0 && !spot) {
      const activity = todo.shift()!
      spot = this.#freeSpot(activity, last)
      if (!spot && activity === "order") todo.length = 0 // too long a queue, and nothing to eat without
    }
    const from = { x: walker.toX, y: walker.toY, z: walker.toZ }
    if (spot) this.#spots.set(walker, spot)
    walker.outing = {
      hangout: spot ? this.#doing(spot, from, last?.activity === "order") : this.#away(this.#along(from)),
      step: -1,
    }
    this.onward(walker)
  }

  /** Puts a new penguin at a spot, already busy there. */
  #settle(spot: Spot): Walker {
    const hangout = this.#doing(spot)
    const walker = this.atStep(
      hangout,
      hangout.steps.findIndex(({ stay }) => stay),
      WALKING_SPEED,
    )
    this.#spots.set(walker, spot)
    this.all.push(walker)
    return walker
  }

  /**
   * What a penguin does at a spot, with the way there from wherever it is. It carries what it needs all the way, but food
   * only if it has just got that at the counter; else that is waiting for it.
   */
  #doing(spot: Spot, from?: Point3, isFromCounter = false): Hangout {
    const { x, y, z, heading, scale, activity } = spot
    const { pose, seconds, gear, lap, bubble } = activityEntry(activity)
    const stay: Stay = {
      pose,
      seconds,
      heading,
      bubble: activity === "order" ? this.#room.order : bubble,
      aim: pose === "throw" ? THROW_DISTANCE : undefined,
      table: { ahead: TO_TABLE.ahead * scale, up: TO_TABLE.up * scale },
    }
    const here = { x, y, z }
    const carried = (gear === "pizza" || gear === "mug") && !isFromCounter ? undefined : gear
    const way: Step[] = (from ? this.#along(from, spot) : []).map((point) => Object.assign({ gear: carried }, point))
    const pet = pose === "pet" || lap ? this.#petNear(spot) : undefined
    const key = `${activity} ${this.#plan.spots.indexOf(spot)}`
    if (carried !== gear) way.push(here) // what waits there isn't in its flippers on the last stretch either
    if (!pet) return { key, steps: [...way, { ...here, gear, stay }], pets: false }
    // It comes over once the penguin is there, and goes home when that is done.
    const steps = [...way, here, { ...here, lap, stay }, here]
    return { key, steps, pets: true, pet: { ...pet, meet: way.length, part: steps.length - 1 } }
  }

  /** The way out, and a break out of sight. */
  #away(way: Point3[]): Hangout {
    const { x, y, z } = this.#plan.aisle[0]!
    const stay = { pose: "stand", seconds: Math.random() * LONGEST_BREAK, heading: 0, hidden: true } as const
    return { key: AWAY, steps: [...way, { x, y, z, stay }], pets: false }
  }

  /** The points of the aisle to go by, from somewhere to a spot, or else to the door. */
  #along(from: Point3, to?: Point3): Point3[] {
    const { aisle } = this.#plan
    const first = aisle.indexOf(nearest(aisle, from))
    const end = to ? aisle.indexOf(nearest(aisle, to)) : 0
    return first <= end ? aisle.slice(first, end + 1) : aisle.slice(end, first + 1).toReversed()
  }

  #freeSpot(activity: Activity, not?: Spot): Spot | undefined {
    const taken = new Set(this.#spots.values())
    const free = this.#plan.spots.filter((spot) => spot.activity === activity && spot !== not && !taken.has(spot))
    return free.length > 0 ? pick(free) : undefined
  }

  /** The pet that lives nearest to a spot and that nobody else is out to play with, if possible one that isn't busy with its toy. */
  #petNear(spot: Spot): Pick<Resident, "key" | "home"> | undefined {
    const wanted = new Set(this.all.map(({ outing }) => outing?.hangout.pet?.key))
    const all = [...this.residents].flatMap(([key, { home, playing }]) =>
      home && !home.round && !wanted.has(key) ? [{ key, home, isPlaying: playing !== undefined }] : [],
    )
    if (all.length === 0) return undefined
    const idle = all.filter(({ isPlaying }) => !isPlaying)
    const free = idle.length > 0 ? idle : all
    const home = nearest(
      free.map((pet) => pet.home),
      spot,
    )
    return free.find((pet) => pet.home === home)
  }
}

/** What a penguin on a break is doing. */
export const AWAY = "away"

const isAway = ({ rest, outing }: Walker) => rest !== undefined && outing!.hangout.key === AWAY

/** Height counts three times, so that a place on the same floor is chosen over one right above or below. */
function nearest<T extends Point3>(places: readonly T[], { x, y, z }: Point3): T {
  const distance = (place: Point3) => Math.hypot(place.x - x, (place.y - y) * 3, place.z - z)
  return places.reduce((best, place) => (distance(place) < distance(best) ? place : best))
}
