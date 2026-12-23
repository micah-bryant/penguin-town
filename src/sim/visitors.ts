import { ahead, Cast, currentStep, keepRight, PET_DISTANCE, pick, type Rest, standingAt, type Walker } from "./cast"
import { PET_COLORS, petAt, type PetHome } from "./pets"
import type { Gear, Hangout, Point3, Resident, Stay, Step } from "./plan"
import { type Activity, activityEntry, type RoomEntry } from "./rooms"
import { board, ridden } from "./escalator"
import { teach } from "./lessons"
import { play } from "./play"
import { attend } from "./salon"
import { show } from "./show"
import { isSamePlace, type Floor, nearest, wayThrough } from "./ways"

/** Somewhere in a room where a penguin can do one thing. */
export interface Spot extends Point3 {
  activity: Activity
  /** The direction to face there. */
  heading: number
  /** How large the furniture is, compared with the sizes in the scripts that made it. */
  scale: number
}

/** What a room's model says about itself. */
export interface RoomPlan extends Floor {
  spots: Spot[]
  /** The lanes of a pool. */
  lanes?: Lane[]
  /** Where the bellhop takes luggage. */
  lift?: Point3 & { heading: number }
  /** Where pets live. */
  pets: PetHome[]
}

/** Where swimmers jump in, the two ends of the lane in the water, and where they climb out by the far one. */
export type Lane = [start: Point3, near: Point3, far: Point3, out: Point3]

/** What goes on in a room. */
type Rules = Pick<
  RoomEntry,
  | "visits"
  | "order"
  | "headcount"
  | "hasEscalators"
  | "sellsPets"
  | "hasConcerts"
  | "hasLessons"
  | "program"
  | "hasWaiter"
>

/** What a room's model marks besides the spots of penguins: the homes of pets that stay there, wander about and race, the round
 * for that, stairs, the lanes of a pool, tables to walk around, and where the bellhop goes. */
export const OTHER_MARKS = ["petHome", "petFloor", "petRacer", "petRound", "stairs", "lane", "table", "lift"]

const WALKING_SPEED = 1.7
/** How far behind the start of a lane penguins step up onto the edge of the pool. */
const BEHIND_START = 0.5
/** How long a song and the applause after it last, in seconds. */
export const SONG = 40.5
export const APPLAUSE = 9
/** How near to the seat of a guest the waiter comes. */
const AT_TABLE = 0.95
/** How long the waiter is at the counter between two guests, at least. */
const AT_COUNTER = 1
/** How long the bellhop waits at the door for the next luggage, in seconds. */
const AT_DOOR = 7
/** How long two who race wait at the start once both are there, in seconds. */
const COUNTDOWN = 2.2
/** How long a penguin waits for company, in seconds, unless what it came for takes longer. */
const PATIENCE = 30
/**
 * How much later the one leaves than the other, in seconds. In much less, the first may just be passing the place of the
 * second on a detour, and then they walk away as one.
 */
const PARTING = 2.6
/** How far apart two can be who face each other, in tiles, and how far they may look past each other, in radians. */
const FACING = { far: 1.35, past: 0.6 }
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
  override readonly water: number
  /** The spot that somebody at another one faces, and is faced from: for chats, board games and duels. */
  readonly #opposite = new Map<Spot, Spot>()
  /** Whom the waiter is on the way to. */
  #served: Walker | undefined
  /** Those who race each other. */
  readonly #rivals = new Map<Walker, Walker>()
  /** The stays of those who have found company. */
  readonly #accompanied = new WeakSet<Rest>()
  /** The stays at a concert or in a lesson of which it is known how long they last. */
  readonly #knowsWhen = new WeakSet<Rest>()
  /** What each will do after this, first things first. */
  readonly #todo = new Map<Walker, Activity[]>()

  /** The room starts out busy: everyone is already doing something or away, except one who is just coming in. */
  constructor(plan: RoomPlan, room: Rules) {
    super()
    this.#plan = plan
    this.water = plan.lanes?.[0]?.[1].y ?? 0
    this.#room = room
    const first = Math.floor(Math.random() * PET_COLORS) // so that others are on the play floor each time
    for (const [i, home] of plan.pets.entries())
      this.residents.set(`pet ${i}`, petAt(home, (first + i) % PET_COLORS, home))
    for (const spot of plan.spots) {
      const other = opposite(spot, plan.spots)
      if (other) this.#opposite.set(spot, other)
    }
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
    // For the first picture, which is the only one with less motion.
    if (room.program === "show") show(0, this.#spots)
    attend(this.#spots)
  }

  /** Puts a new penguin with somebody who is alone, or else halfway through a visit, if there is a free spot for that. */
  #start(): boolean {
    const company = this.#company()
    if (company) {
      this.#settle(company)
      return true
    }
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
    for (const walker of this.all) keepRight(walker, walker.rest || currentStep(walker)?.gait ? 0 : ASIDE, seconds)
    super.advance(seconds)
    if (this.#room.hasEscalators) board(this.all, this.clock, seconds)
    this.#pairUp()
    this.#perform()
    const { hasLessons, program } = this.#room
    if (program === "play") play(this.clock, this.#spots, this.#knowsWhen)
    if (program === "show") show(this.clock, this.#spots)
    attend(this.#spots)
    if (hasLessons) teach(this.clock, this.#spots, this.#knowsWhen, hasLessons === "class")
    this.#race()
    this.#serve()
    this.#carry()
    for (const walker of this.all) if (isAway(walker)) walker.pet = undefined // it comes back without
  }

  /**
   * Two who face each other do what they came for together, for as long as it takes from when the second one is there.
   * The one is always a turn ahead of the other, and neither has a clock below zero, which not every pose can take.
   */
  #pairUp() {
    for (const [walker, spot] of this.#spots) {
      const other = this.#opposite.get(spot)
      if (!other || !walker.rest) continue
      const partner = this.#at(other)
      const rest = partner?.rest
      const { pose, alone = pose, seconds, turns = 0 } = activityEntry(spot.activity)
      walker.rest.pose = rest ? pose : alone
      if (!rest || this.#accompanied.has(walker.rest)) continue
      // Those who are at it when the room opens began a while ago, and go on to the end.
      const since = Math.min(walker.rest.time, rest.time)
      const start = this.clock - since
      currentStep(walker)!.stay!.offset = start
      currentStep(partner!)!.stay!.offset = start - turns
      for (const each of [walker.rest, rest]) {
        each.seconds = each.time + seconds - (since % seconds) + (each === rest ? 0 : PARTING)
        this.#accompanied.add(each)
      }
    }
  }

  #at(spot: Spot): Walker | undefined {
    for (const [walker, taken] of this.#spots) if (taken === spot) return walker
    return undefined
  }

  /** A free spot opposite somebody who is there alone, or on the way there. */
  #company(not?: Spot): Spot | undefined {
    const spots = [...this.#spots].flatMap(([{ rest }, spot]) => {
      const other = this.#opposite.get(spot)
      return other && other !== not && !(rest && this.#accompanied.has(rest)) && !this.#at(other) ? [other] : []
    })
    return spots.length > 0 ? pick(spots) : undefined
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
    const hasOrdered = last !== undefined && isOrder(last.activity)
    let bought = last && activityEntry(last.activity).takesHome ? activityEntry(last.activity).gear : undefined
    // Whoever is alone somewhere gets company first, but nobody lets the food get cold, or puts down what it has bought.
    let spot = hasOrdered || bought ? undefined : this.#company(last)
    while (todo.length > 0 && !spot) {
      const activity = todo.shift()!
      spot = this.#freeSpot(activity, last)
      // With no free place to stay a while, it takes that home at once.
      if (!spot && hasOrdered && activityEntry(activity).takesHome) bought = activityEntry(activity).gear
      if (!spot && isOrder(activity)) todo.length = 0 // too long a queue, and nothing to eat without
    }
    const from = { x: walker.toX, y: walker.toY, z: walker.toZ }
    if (spot) this.#spots.set(walker, spot)
    walker.outing = {
      hangout: spot ? this.#doing(spot, from, hasOrdered) : this.#away(this.#way(from), bought),
      step: -1,
    }
    this.onward(walker)
  }

  /** Puts a new penguin at a spot, already busy there. */
  #settle(spot: Spot): Walker {
    const hangout = this.#doing(spot)
    const isSwim = hangout.steps.some(({ gait }) => gait === "swim")
    const first = hangout.steps.findIndex(({ stay }) => stay)
    const walker = isSwim ? this.#inTheWater(hangout) : this.atStep(hangout, first, WALKING_SPEED)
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
    const { pose, seconds, inTime, alone, gear, lap, bubble, wears } = activityEntry(activity)
    const other = this.#opposite.get(spot)
    const stay: Stay = {
      pose: alone ?? pose,
      seconds: other ? Math.max(seconds, PATIENCE) : seconds,
      offset: inTime ? 0 : undefined,
      heading,
      bubble: activity === "order" ? this.#room.order : bubble,
      aim: pose === "throw" ? THROW_DISTANCE : undefined,
      table: { ahead: TO_TABLE.ahead * scale, up: TO_TABLE.up * scale },
    }
    const here = { x, y, z }
    const isServed = gear === "pizza" && this.#room.hasWaiter === true
    const carried =
      (gear === "pizza" || gear === "mug" || gear === "tray") && (isServed || !isFromCounter) ? undefined : gear
    if (isServed && from) Object.assign(stay, { pose: "sit", seconds: Infinity }) // until it is brought
    const way: Step[] = (from ? this.#way(from, spot) : []).map((point) => Object.assign({ gear: carried }, point))
    const pet = pose === "pet" || lap ? this.#petNear(spot) : undefined
    const key = `${activity} ${this.#plan.spots.indexOf(spot)}`
    if (carried !== gear) way.push(here) // what waits there isn't in its flippers on the last stretch either
    const lane = activity === "lengths" ? this.#plan.lanes?.find(([start]) => isSamePlace(start, spot)) : undefined
    // Up onto the edge right behind the start, clear of whoever stands at the next one.
    if (lane && from) way.push({ ...ahead(here, heading, -BEHIND_START), y: 0 })
    if (lane) return { key, steps: [...way, { ...here, stay }, ...this.#swim(lane)], pets: false }
    if (!pet) return { key, steps: [...way, { ...here, gear, stay }], pets: false, wears }
    // It comes over once the penguin is there, and goes home when that is done.
    const steps = [...way, here, { ...here, lap, stay }, here]
    return { key, steps, pets: true, pet: { ...pet, meet: way.length, part: steps.length - 1 } }
  }

  /** A new penguin, somewhere on one of its lengths. */
  #inTheWater(hangout: Hangout): Walker {
    const lengths = hangout.steps.flatMap(({ gait }, i) => (gait === "swim" ? [i] : []))
    const step = pick(lengths) - 1
    const { x, y, z } = hangout.steps[step]!
    const walker: Walker = { ...standingAt(x, y, z, 0, WALKING_SPEED), outing: { hangout, step } }
    this.onward(walker)
    walker.progress = Math.random()
    return walker
  }

  /** What comes after the start in a lane: a jump into the water, three lengths, and out over the edge. */
  #swim([start, near, far, out]: Lane): Step[] {
    const speed = 1.15 + Math.random() * 0.35
    const swum = Array.from([far, near, far], (end): Step => ({ ...end, gait: "swim", speed }))
    const heading = Math.atan2(out.x - far.x, out.z - far.z)
    const drying: Step = { ...out, stay: { pose: "shiver", seconds: 2.5, heading } }
    return [...hopOver(start, near, 0.25), ...swum, ...hopOver(far, out, 0.2), drying]
  }

  /** Two who stand at the start of their lanes jump in at once, and whoever is out first celebrates. */
  #race() {
    if (!this.#plan.lanes?.length) return
    const swimmers = [...this.#spots].flatMap(([walker, { activity }]) => (activity === "lengths" ? [walker] : []))
    const ready = swimmers.filter((walker) => walker.rest?.pose === "stand" && !this.#rivals.has(walker))
    if (ready.length > 1) {
      const [one, other] = ready as [Walker, Walker]
      for (const { rest } of [one, other]) rest!.seconds = rest!.time + COUNTDOWN
      this.#rivals.set(one, other).set(other, one)
    }
    for (const walker of swimmers) {
      const rival = this.#rivals.get(walker)
      if (!rival || walker.rest?.pose !== "shiver") continue
      walker.rest.pose = "rejoice"
      this.#rivals.delete(walker)
      this.#rivals.delete(rival)
    }
  }

  /** The waiter takes a pizza from the counter to whoever has waited longest at a table, who then eats it, and goes back. */
  #serve() {
    if (!this.#room.hasWaiter) return
    const found = [...this.#spots].find(([, { activity }]) => activity === "wait")
    if (!found) return
    const [waiter, post] = found
    if (waiter.rest?.seconds === Infinity) {
      if (waiter.rest.time < AT_COUNTER) return
      const waiting = [...this.#spots].filter(([{ rest }, { activity }]) => activity === "eat" && rest?.pose === "sit")
      const [guest, table] = waiting.toSorted(([a], [b]) => b.rest!.time - a.rest!.time)[0] ?? []
      if (!guest || !table) return
      this.#served = guest
      const way = wayThrough(this.#plan, post, table)
      const last = way.at(-1) ?? post
      const far = Math.hypot(table.x - last.x, table.z - last.z)
      const share = Math.max(0, 1 - AT_TABLE / far)
      const beside = { x: last.x + (table.x - last.x) * share, y: last.y, z: last.z + (table.z - last.z) * share }
      const heading = Math.atan2(table.x - beside.x, table.z - beside.z)
      // The pizza is on the table by the time it stands there.
      const there: Step = { ...beside, stay: { pose: "stand", seconds: 1.4, heading } }
      const home: Step = { ...at(post), stay: { pose: "stand", seconds: Infinity, heading: post.heading } }
      this.#errand(waiter, [
        ...[...way, beside].map(({ x, y, z }): Step => ({ x, y, z, gear: "pizza" })),
        there,
        ...way.toReversed(),
        home,
      ])
    } else if (waiter.rest && this.#served) {
      const eating = { pose: "eat", seconds: activityEntry("eat").seconds } as const
      Object.assign(currentStep(this.#served)!.stay!, eating) // by which the pizza gets less
      Object.assign(this.#served.rest!, eating, { time: 0 })
      this.#served = undefined
    }
  }

  /** The bellhop takes the luggage of those who come from the door to the lift, and the empty trolley back. */
  #carry() {
    const { lift } = this.#plan
    if (!lift) return
    const [bellhop, post] = [...this.#spots].find(([, { activity }]) => activity === "bellhop") ?? []
    if (!bellhop || !post || bellhop.rest?.seconds !== Infinity || bellhop.rest.time < AT_DOOR) return
    const way = wayThrough(this.#plan, post, lift)
    this.#errand(bellhop, [
      ...[...way, lift].map(pushing("luggage")),
      { ...at(lift), gear: "trolley", stay: { pose: "stand", seconds: 5, heading: lift.heading } },
      ...[...way.toReversed(), post].map(pushing("trolley")),
      { ...at(post), gear: "luggage", stay: { pose: "stand", seconds: Infinity, heading: post.heading } },
    ])
  }

  /** Sends somebody who belongs to the room off at once, on a way that ends where it began. */
  #errand(walker: Walker, steps: Step[]) {
    walker.outing = { hangout: { ...walker.outing!.hangout, steps }, step: -1 }
    walker.rest = undefined
    this.onward(walker)
  }

  #way(from: Point3, to?: Point3): Step[] {
    const way = wayThrough(this.#plan, from, to)
    return this.#room.hasEscalators ? ridden(from, way) : way
  }

  /** The way out, with what it takes home, and a break out of sight. */
  #away(way: Step[], gear?: Gear): Hangout {
    const { x, y, z } = this.#plan.aisle[0]!
    const stay = { pose: "stand", seconds: Math.random() * LONGEST_BREAK, heading: 0, hidden: true } as const
    return { key: AWAY, steps: [...way.map((step) => ({ ...step, gear })), { x, y, z, stay }], pets: false }
  }

  /**
   * At a concert all play one song together, then bow while the others clap. Nobody leaves in the middle of a song: each
   * stays for a few of them, those who play for longer, and goes at some moment of the applause.
   */
  #perform() {
    if (!this.#room.hasConcerts) return
    const now = this.clock % (SONG + APPLAUSE)
    for (const [{ rest }, { activity }] of this.#spots) {
      const { pose, between } = activityEntry(activity)
      if (!rest || !between) continue
      rest.pose = now < SONG ? pose : between
      if (this.#knowsWhen.has(rest)) continue
      this.#knowsWhen.add(rest)
      // Whoever comes in the second half of a song and its applause stays for the next one too.
      const songs = 1 + Math.floor(Math.random() * (between === "bow" ? 4 : 2)) + Math.round(now / (SONG + APPLAUSE))
      const goes = Math.random() * (APPLAUSE - 3)
      rest.seconds = rest.time + songs * (SONG + APPLAUSE) - now - goes
    }
  }

  #freeSpot(activity: Activity, not?: Spot): Spot | undefined {
    const taken = new Set(this.#spots.values())
    const free = this.#plan.spots.filter((spot) => spot.activity === activity && spot !== not && !taken.has(spot))
    const isAccompanied = free.filter((spot) => this.#opposite.has(spot) && this.#at(this.#opposite.get(spot)!))
    return free.length > 0 ? pick(isAccompanied.length > 0 ? isAccompanied : free) : undefined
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

/** The nearest spot for the same thing that faces a spot and that it faces, if that is something for two. */
function opposite(spot: Spot, spots: readonly Spot[]): Spot | undefined {
  if (activityEntry(spot.activity).turns === undefined) return undefined
  const looksAt = (from: Spot, to: Spot) =>
    Math.cos(from.heading - Math.atan2(to.x - from.x, to.z - from.z)) > Math.cos(FACING.past)
  const far = (other: Spot) => Math.hypot(other.x - spot.x, other.y - spot.y, other.z - spot.z)
  return spots
    .filter((other) => other !== spot && other.activity === spot.activity && far(other) < FACING.far)
    .filter((other) => looksAt(spot, other) && looksAt(other, spot))
    .toSorted((a, b) => far(a) - far(b))[0]
}

const isOrder = (activity: Activity) => activity === "order" || activity === "buyLunch"

/** A hop from one place to another, so high over the higher one. */
const hopOver = (from: Point3, to: Point3, high: number): Step[] => [
  { x: (from.x + to.x) / 2, y: Math.max(from.y, to.y) + high, z: (from.z + to.z) / 2, gait: "hop", speed: 2 },
  { ...to, gait: "hop", speed: 2 },
]

const at = ({ x, y, z }: Point3): Point3 => ({ x, y, z })

const pushing =
  (gear: Gear) =>
  ({ x, y, z }: Point3): Step => ({ x, y, z, gait: "cart", gear })

/** What a penguin on a break is doing. */
export const AWAY = "away"

const isAway = ({ rest, outing }: Walker) => rest !== undefined && outing!.hangout.key === AWAY
