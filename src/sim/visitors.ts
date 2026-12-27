import {
  ahead,
  Cast,
  currentStep,
  keepRight,
  PET_DISTANCE,
  pick,
  type Rest,
  speedOf,
  standingAt,
  type Walker,
} from "./cast"
import { type Pet, PET_COLORS, RED, petAt, type PetHome } from "./pets"
import type { Pace } from "./pace"
import type { Gear, Hangout, Point3, Resident, Stay, Step } from "./plan"
import { type Activity, activityEntry, type RoomEntry } from "./rooms"
import { FLAVORS, give, openBar, takeCoffee, tendBar, waiting } from "./bar"
import { seatFor, throwBall } from "./ball"
import { MEETINGS } from "./company"
import { Thoughts } from "./thoughts"
import { board, ridden } from "./escalator"
import { changeClothes, putOnGifts } from "./fittingRooms"
import { findPapers, IN_DRAWER, mindBoiler } from "./boilerRoom"
import { shootHoops } from "./hoops"
import { teach } from "./lessons"
import { Limbo } from "./limbo"
import { rideCart } from "./mineCart"
import { OreCart, wearHelmets } from "./caveMine"
import { goFishing } from "./fishing"
import { fly, openBeacon } from "./beacon"
import { shoot } from "./cannon"
import { playFourInARow } from "./fourInARow"
import { Lounge } from "./lounge"
import { isClear, isMovingIn, keepingRight, PetShop } from "./petShop"
import { HANDS_OVER, notesOf, openOffice, runOffice, TURNS_AROUND } from "./office"
import { bake, openPizzeria, takePizza } from "./pizzaParlor"
import { play } from "./play"
import { REACH } from "./pose"
import { bringing, fetching, hasGoodPage, Press } from "./press"
import { attend } from "./salon"
import { show } from "./show"
import { openBook, tellStory } from "./story"
import { surf } from "./surfing"
import { sway } from "./hammocks"
import { comeDown, goAloft, type Rigging } from "./rigging"
import { rock } from "./rockingHorse"
import { watchCell } from "./cell"
import { Shaft } from "./shaft"
import { isSamePlace, type Floor, nearest, overMat, wayThrough } from "./ways"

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
  /** Out of sight behind a second door that guests come and go by. */
  backDoor?: Point3
  /** Out of sight behind the door by which the waiter fetches what guests eat. */
  kitchen?: Point3 & { heading: number }
  /** Where the bellhop takes luggage. */
  lift?: Point3 & { heading: number }
  /** Where the bin for the newspapers and the press itself are reached from, where papers are printed. */
  paperBin?: Point3 & { heading: number }
  paperFeed?: Point3 & { heading: number }
  /** Where pets live. */
  pets: PetHome[]
  /** Where the keeper of a shop looks after pets: where the pet is then, facing the keeper. */
  petCare?: (Point3 & { heading: number })[]
  /** The way up a rope ladder on a ship. */
  rigging?: Rigging
}

/** Where swimmers jump in, the two ends of the lane in the water, and where they climb out by the far one. */
export type Lane = [start: Point3, near: Point3, far: Point3, out: Point3]

/** What goes on in a room. */
type Rules = Pick<
  RoomEntry,
  | "visits"
  | "order"
  | "headcount"
  | "pace"
  | "hasEscalators"
  | "sellsPets"
  | "hasConcerts"
  | "hasLessons"
  | "program"
  | "hasWaiter"
  | "hasFourInARow"
  | "hasMatches"
>

/** What a room's model marks besides the spots of penguins: the homes of pets that stay there, bounce, wander about and race, the
 * round for that, those for sale and where they are looked after, stairs, the lanes of a pool, tables to walk around, where the
 * bellhop goes, the mat by the front door, a second door or a ladder, where newspapers are fetched and
 * printed, and the way up a rope ladder. */
export const OTHER_MARKS = [
  "petHome",
  "petBouncer",
  "petCannon",
  "petForSale",
  "petFloor",
  "petRacer",
  "petRound",
  "petCare",
  "stairs",
  "lane",
  "table",
  "lift",
  "mat",
  "backDoor",
  "kitchen",
  "ladder",
  "paperBin",
  "paperFeed",
  "rigging",
]

/** How fast a waiter hurries from table to table. */
const BRISK = 2.1
/** How far behind the start of a lane penguins step up onto the edge of the pool. */
const BEHIND_START = 0.5
/** How long a song and the applause after it last, in seconds. */
export const SONG = 40.5
export const APPLAUSE = 9
/** How near to the seat of a guest the waiter comes. With coffee, it stops right before that. */
const AT_TABLE = 0.95
/** How near to somebody at a desk the messenger comes, and how fast. */
const [AT_DESK, RUNS] = [0.4, 2.1]
/** How long the waiter is at the counter between two guests, at least, and in the kitchen. */
const [AT_COUNTER, IN_KITCHEN] = [1, 0.8]
/** From how near a pet hops straight to somebody, and from how high up on it is in the hutch of the Pet Shop. */
const [NEARBY, IN_HUTCH] = [1, 0.15]
/** How long the bellhop waits at the door for the next luggage, in seconds. */
const AT_DOOR = 7
/** How long the keeper of the Pet Shop stays at the counter before looking after another pet, and how long that takes. */
const [KEEPS_SHOP, BRUSHES] = [40, 9]
/** How long two who race wait at the start once both are there, in seconds. */
const COUNTDOWN = 2.2
/** How far apart two can be who face each other, in tiles, and how far they may look past each other, in radians. */
const FACING = { far: 1.35, past: 0.6 }
/** Seconds a penguin stays away between visits, at most. */
const LONGEST_BREAK = 25
/** How long those who come in from the snow shake it off, in seconds, and its color. */
const [SHAKES, SNOW] = [1.5, 0xffffff]
/** The middle of a table, seen from the seat beside it, in the sizes of the scripts in blender/rooms. */
const TO_TABLE = { ahead: 0.3, up: 0.17 }
/** The middle of the bin that amber is tipped into, seen from the spot before it, in the sizes of the same scripts. */
const IN_BIN = { ahead: 0.46, up: 0.3 }
/** The same for the cart of the Cave Mine. */
const IN_CART = { ahead: 0.6, up: 0.37 }
/** What penguins bring what they have dug up to, and what they do before that. */
const FOUND: Partial<Record<Activity, readonly Activity[]>> = { tip: ["mine"], stash: ["shovel", "hammer"] }
/** How long somebody is delighted with what it has found, in seconds. */
const DELIGHTED = 4
/** How far apart those stay who walk one after the other, in tiles. */
const APART = 0.36
/** The same where one of them has a tuba around it. */
const AROUND_TUBA = 0.62
/** How fast penguins climb a ladder, and how many of them take it rather than the door. */
const LADDER = { speed: 0.75, share: 0.5 }
/** How far to the right of the aisle penguins walk, so that those who meet get past each other. */
const ASIDE = 0.13
/** How far they step aside for each tile they walk, until they are there. */
const SIDEWAYS = 0.3

/** The penguins in one room. They come in, follow a list of things to do, and leave again. */
export class Visitors extends Cast {
  readonly #plan: RoomPlan
  readonly #room: Rules
  /** The spot each is at or heading for, which nobody else can use meanwhile. */
  readonly #spots = new Map<Walker, Spot>()
  override readonly water: number
  /** The spot that somebody at another one faces, and is faced from: for chats, board games and duels. */
  readonly #opposite = new Map<Spot, Spot>()
  /** Whom the waiter is on the way to, and where it will stand then. */
  #served: { guest: Walker; there: Step } | undefined
  /** Who sells pets, where they are for sale. */
  readonly #petShop: PetShop | undefined
  /** What goes on in the Dance Lounge. */
  readonly lounge: Lounge | undefined
  /** Whom each who waits lets go ahead. */
  readonly #ahead = new Map<Walker, Walker>()
  /** The newspapers of the Book Room. */
  readonly press: Press | undefined
  /** The bar in the Surf Shop that penguins go under. */
  readonly limbo: Limbo | undefined
  /** The cart for the amber of the Cave Mine. */
  readonly oreCart: OreCart | undefined
  /** The lift by which penguins come and go, where the aisle starts straight below. */
  readonly shaft: Shaft | undefined
  /** Those who race each other. */
  readonly #rivals = new Map<Walker, Walker>()
  /** The stays at a concert, in a lesson or at a boiler of which it is known how long they last. */
  readonly #knowsWhen = new WeakSet<Rest>()
  /** What each will do after this, first things first. */
  readonly #todo = new Map<Walker, Activity[]>()
  readonly thoughts = new Thoughts()

  /** The room starts out busy: everyone is already doing something or away, except one who is just coming in. */
  constructor(plan: RoomPlan, room: Rules) {
    super()
    this.#plan = plan
    this.water = plan.lanes?.[0]?.[1].y ?? 0
    this.#room = room
    if (room.sellsPets) this.#petShop = new PetShop(plan)
    if (room.hasMatches) this.lounge = new Lounge()
    if (plan.paperBin) this.press = new Press()
    if (plan.spots.some(({ activity }) => activity === "limbo")) this.limbo = new Limbo()
    if (plan.spots.some(({ activity }) => activity === "stash")) this.oreCart = new OreCart()
    const [start, next] = plan.aisle as [Point3, Point3]
    if (start.x === next.x && start.z === next.z) this.shaft = new Shaft(start, next)
    const first = Math.floor(Math.random() * PET_COLORS) // so that others are on the play floor each time
    for (const [i, home] of plan.pets.entries())
      this.residents.set(`pet ${i}`, petAt(home, home.bounces ?? (home.flies ? RED : (first + i) % PET_COLORS), home))
    for (const spot of plan.spots) {
      const other = opposite(spot, plan.spots)
      if (other) this.#opposite.set(spot, other)
    }
    for (const spot of plan.spots) if (activityEntry(spot.activity).seconds === Infinity) this.#settle(spot)
    this.#tellStory()
    const [least, most] = room.headcount
    const inside = least + Math.floor(Math.random() * (most - least + 1))
    for (let i = 1; i < most; i++) {
      if (i >= inside || !this.#start()) this.all.push(this.atStep(this.#away([]), 0))
    }
    const { x, y, z } = plan.aisle[0]!
    const newcomer = standingAt(x, y, z, 0, this.pace)
    this.all.push(newcomer)
    this.#visit(newcomer)
    // For the first picture, which is the only one with less motion.
    openBar(this.#spots)
    openPizzeria(this.#spots)
    openOffice(this.#spots)
    openBook(this.#spots)
    openBeacon(this.#spots)
    this.press?.open(this.#spots)
    this.meet()
    this.#goOn()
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
        const spot = this.#freeSpot(activity, undefined, visit[k + 1])
        return spot ? [{ spot, todo: visit.slice(k + 1) }] : []
      }),
    )
    if (starts.length === 0) return false
    const { spot, todo } = pick(starts)
    this.#settle(spot, todo)
    return true
  }

  protected override get pace(): Pace {
    return this.#room.pace ?? "walk"
  }

  override advance(seconds: number) {
    for (const walker of this.all) {
      const isWalking = !walker.rest && !currentStep(walker)?.gait
      // By how far it walks, so that the ways past tables and others are the same at every pace.
      if (isWalking) keepRight(walker, ASIDE, SIDEWAYS * speedOf(walker) * seconds)
      else keepRight(walker, 0, seconds / 2)
    }
    super.advance(seconds)
    this.shaft?.advance(this.all, seconds)
    if (this.#room.hasEscalators) board(this.all, this.clock, seconds)
    this.#perform()
    const { hasLessons, program } = this.#room
    if (program === "play") play(this.clock, this.#spots, this.#knowsWhen)
    tendBar(this.#spots, seconds)
    bake(this.#spots)
    if (hasLessons) teach(this.clock, this.#spots, this.#knowsWhen, hasLessons === "class")
    this.#race()
    this.#serve()
    this.#carry()
    this.#bringNote()
    this.#print(seconds)
    this.#petShop?.advance(this.clock, this.#spots, this)
    this.#tend()
    this.#goOn()
    for (const [walker, spot] of this.#spots)
      if (spot.activity === "fetch") throwBall(walker, spot, activityEntry("fetch").seconds, this.clock, this)
    for (const walker of this.all) if (isAway(walker)) walker.pet = undefined // it comes back without
  }

  /** What goes on by the clock alone, in the first picture too. */
  #goOn() {
    const [clock, spots] = [this.clock, this.#spots]
    if (this.#room.program === "show") show(clock, spots)
    attend(spots)
    shootHoops(clock, spots)
    changeClothes(clock, spots)
    putOnGifts(spots)
    mindBoiler(clock, spots, this.#knowsWhen)
    findPapers(spots.keys())
    if (this.#room.hasFourInARow) playFourInARow(clock, this.all)
    goFishing(clock, spots)
    fly(spots)
    shoot(clock, this.residents.values(), spots)
    rideCart(spots)
    wearHelmets(spots, (walker) => !this.#todo.get(walker)?.some((activity) => FOUND.stash!.includes(activity)))
    this.oreCart?.advance(clock, spots)
    this.lounge?.advance(clock, spots)
    this.#tellStory()
    surf(clock, spots, this.#knowsWhen)
    this.limbo?.advance(clock, spots)
    sway(spots)
    rock(spots)
    watchCell(clock, spots)
  }

  /** Where there is something to do. */
  get places(): readonly Spot[] {
    return this.#plan.spots
  }

  #at(spot: Spot): Walker | undefined {
    for (const [walker, taken] of this.#spots) if (taken === spot) return walker
    return undefined
  }

  /** A free spot opposite somebody who is there alone, or on the way there. */
  #company(not?: Spot): Spot | undefined {
    const wanted = this.wanted()
    if (not && this.#opposite.has(not)) wanted.delete(this.#keyOf(this.#opposite.get(not)!)) // it was the one who was alone
    const spots = this.#plan.spots.filter((spot) => !isAgain(spot, not) && wanted.has(this.#keyOf(spot)))
    return spots.length > 0 ? pick(spots) : undefined
  }

  #keyOf(spot: Spot): string {
    return `${spot.activity} ${this.#plan.spots.indexOf(spot)}`
  }

  /** Whoever is on a break comes in early, and goes to whoever is alone. */
  protected call() {
    const rest = this.all.find(isAway)?.rest
    if (rest) rest.seconds = rest.time
  }

  /** Somebody comes in early when it gets too quiet. */
  protected override everySecond() {
    const [least, most] = this.#room.headcount
    const away = this.all.filter(isAway)
    const breaks = away.map(({ rest }) => rest!)
    if (most - breaks.length < least) breaks[0]!.seconds = breaks[0]!.time
  }

  /** Whoever would walk right inside somebody else who goes the same way lets that one go ahead. */
  protected override waits(walker: Walker): boolean {
    this.#ahead.delete(walker)
    if (currentStep(walker)?.gait) return false
    if (this.shaft?.isTakenFor(walker, this.all)) return true
    const [here, there] = [
      { x: 0, y: 0, z: 0 },
      { x: 0, y: 0, z: 0 },
    ]
    this.locate(walker, here)
    const first = this.all.find((other, i) => {
      if (other === walker || other.rest || currentStep(other)?.gait) return false
      this.locate(other, there)
      const [x, z] = [there.x - here.x, there.z - here.z]
      const apart = [walker, other].some((each) => currentStep(each)?.gear === "tuba") ? AROUND_TUBA : APART
      if (Math.hypot(x, there.y - here.y, z) > apart || Math.cos(other.heading - walker.heading) < 0.9) return false
      const lead =
        x * (Math.sin(walker.heading) + Math.sin(other.heading)) +
        z * (Math.cos(walker.heading) + Math.cos(other.heading))
      return Math.abs(lead) > 0.001 ? lead > 0 : i < this.all.indexOf(walker)
    })
    if (!first) return false
    // Three side by side on ways that come together could wait for each other in a ring, for good.
    for (let next: Walker | undefined = first; next; next = this.#ahead.get(next)) if (next === walker) return false
    this.#ahead.set(walker, first)
    return true
  }

  /** Everyone in a room is always out to do something. */
  protected decide() {}

  /** Whoever digs goes on until there is room for what it finds, and nobody leaves with a helmet of the mine. */
  protected override goesOn(walker: Walker): boolean {
    const [todo = [], spot] = [this.#todo.get(walker), this.#spots.get(walker)]
    if (!spot) return false
    const isPuttingOn = spot.activity === "helmet" && todo.includes("helmet")
    if (isPuttingOn)
      return !todo.slice(0, todo.indexOf("helmet")).some((activity) => !FOUND[activity] && this.#freeSpot(activity))
    if (todo.includes("helmet") && !this.#canGetHelmet(todo)) return true
    return FOUND[todo[0]!]?.includes(spot.activity) === true && !this.#freeSpot(todo[0]!)
  }

  /** Whether there is room at the trough. One place is left for those who put a helmet back, or all could wait for each other. */
  #canGetHelmet(todo: readonly Activity[]): boolean {
    const taken = [...this.#spots.values()].filter(({ activity }) => activity === "helmet").length
    const places = this.#plan.spots.filter(({ activity }) => activity === "helmet").length
    const hasOneYet = todo.filter((activity) => activity === "helmet").length === 1
    return taken < (hasOneYet ? places : places - 1)
  }

  /** Goes to the next thing on its list that has a free spot, then on a break, and after that comes for another visit. */
  protected finish(walker: Walker) {
    const spot = this.#spots.get(walker)
    if (!spot) return this.#visit(walker)
    this.#next(walker)
  }

  #visit(walker: Walker) {
    const { aisle, ladder } = this.#plan
    if (ladder) {
      // Out of sight, it can be at the other way in by now, but there is room for only one on a ladder.
      const { x, y, z } = this.#takesLadder() ? ladder[2]! : aisle[0]!
      Object.assign(walker, { fromX: x, toX: x, fromY: y, toY: y, fromZ: z, toZ: z, heading: Math.PI })
    }
    // Nobody comes to dig while there is no room at the trough with the helmets.
    const visits = this.#room.visits.filter((visit) => !visit.includes("helmet") || this.#canGetHelmet(visit))
    this.#todo.set(walker, [...pick(visits)])
    this.#next(walker)
  }

  #next(walker: Walker) {
    const last = this.#spots.get(walker)
    const todo = this.#todo.get(walker) ?? []
    const dress = dressFor(todo)
    this.#spots.delete(walker)
    const hasOrdered = last !== undefined && isOrder(last.activity)
    const takesHome = last && activityEntry(last.activity).takesHome
    const paper = currentStep(walker)?.gear === "newspaper" ? "newspaper" : undefined
    let bought = takesHome ? activityEntry(last.activity).gear : paper
    // Whoever is alone somewhere gets company first, but nobody lets the food get cold, or puts down what it has bought or dug up.
    let spot = hasOrdered || bought || (todo[0] && FOUND[todo[0]]) ? undefined : this.#company(last)
    while (todo.length > 0 && !spot) {
      const activity = todo.shift()!
      if (FOUND[activity] && !(last && FOUND[activity].includes(last.activity))) continue // it hasn't dug up anything
      spot = this.#freeSpot(activity, last, todo[0])
      // With no free place to stay a while, it takes that home at once.
      if (!spot && hasOrdered && activityEntry(activity).takesHome) bought = activityEntry(activity).gear
      if (!spot && isOrder(activity)) todo.length = 0 // too long a queue, and nothing to eat without
    }
    const from = { x: walker.toX, y: walker.toY, z: walker.toZ }
    if (spot) this.#spots.set(walker, spot)
    const hangout = spot ? this.#doing(spot, from, hasOrdered, paper) : this.#leaving(from, last === undefined, bought)
    if (last && activityEntry(last.activity).hops) hangout.steps.splice(0, 1, ...hopOver(from, hangout.steps[0]!, 0.25))
    if (spot?.activity === "stash") hangout.steps.unshift(finding(from, walker.heading))
    // It keeps on what it has tried on until it has left, and comes in with what it needs later.
    hangout.wears = (last && walker.outing!.hangout.wears) ?? hangout.wears ?? dress
    walker.outing = { hangout, step: -1 }
    walker.pace = (spot && activityEntry(spot.activity).pace) ?? this.pace
    this.onward(walker)
  }

  /** Puts a new penguin at a spot, already busy there. */
  #settle(spot: Spot, todo: Activity[] = []): Walker {
    const hangout = this.#doing(spot)
    const visit = this.#room.visits.find((each) => each.includes(spot.activity)) ?? []
    // Whoever has yet to put its helmet of the mine back got that before.
    if (spot.activity !== "helmet" && todo.filter((each) => each === "helmet").length === 1) hangout.wears = "digger"
    hangout.wears ??= dressFor(visit)
    const isSwim = hangout.steps.some(({ gait }) => gait === "swim")
    const first = hangout.steps.findIndex(({ stay }) => stay)
    const walker = isSwim ? this.#inTheWater(hangout) : this.atStep(hangout, first)
    this.#spots.set(walker, spot)
    this.#todo.set(walker, todo)
    this.all.push(walker)
    return walker
  }

  /**
   * What a penguin does at a spot, with the way there from wherever it is. It carries what it needs all the way, but food or a
   * paper only if it has just got that at the counter or a cabinet; else that is waiting for it.
   */
  #doing(spot: Spot, from?: Point3, isFromCounter = false, paper?: Gear): Hangout {
    const { x, y, z, heading, scale, activity } = spot
    const { pose, seconds, inTime, forTwo, lap, hops, bubble, wears, color, gear = paper } = activityEntry(activity)
    const other = this.#opposite.get(spot)
    const into = activity === "tip" ? IN_BIN : activity === "stash" ? IN_CART : undefined
    const stay: Stay = {
      pose: forTwo && !other ? MEETINGS[pose]!.both!.alone : pose,
      // Until it has its pet, or its newspaper.
      seconds: (activity === "order" && this.#room.sellsPets) || activity === "paper" ? Infinity : seconds,
      company: other && [this.#keyOf(other)],
      offset: inTime ? 0 : undefined,
      heading,
      bubble: activity === "order" ? this.#room.order : bubble,
      color: activity === "smoothie" ? pick(FLAVORS) : color,
      takes: activity === "rummage" ? { ...ahead(spot, heading, IN_DRAWER.ahead), y: y + IN_DRAWER.up } : undefined,
      puts: into && { ...ahead(spot, heading, into.ahead * scale), y: y + into.up * scale },
      table: { ahead: TO_TABLE.ahead * scale, up: TO_TABLE.up * scale },
    }
    const here = { x, y, z }
    const isServed = activity === "smoothie" || (this.#room.hasWaiter === true && (gear === "pizza" || gear === "mug"))
    const isFetched =
      gear === "pizza" || gear === "mug" || gear === "tray" || activity === "rummage" || activity === "hammer"
    const carried = isFetched && (isServed || !isFromCounter) ? undefined : gear
    if (isServed && from) Object.assign(stay, { pose: "sit", seconds: Infinity }) // until it is brought
    const way: Step[] = (from ? this.#way(from, spot) : []).map((point) => Object.assign({ gear: carried }, point))
    const isFetch = activity === "fetch"
    const pet = pose === "pet" || lap || isFetch ? this.#petNear(spot, isFetch) : undefined
    if (isFetch) stay.pet = [seatFor(spot)]
    const key = this.#keyOf(spot)
    if (hops && from) way.push(...hopOver(way.at(-1) ?? from, here, 0.25))
    if (carried !== gear) way.push(here) // what waits there isn't in its flippers on the last stretch either
    const lane = activity === "lengths" ? this.#plan.lanes?.find(([start]) => isSamePlace(start, spot)) : undefined
    // Up onto the edge right behind the start, clear of whoever stands at the next one.
    if (lane && from) way.push({ ...ahead(here, heading, -BEHIND_START), y: 0 })
    if (lane) return { key, steps: [...way, { ...here, stay }, ...this.#swim(lane)], pets: false }
    if (!pet) return { key, steps: [...way, { ...here, gear, stay }], pets: false, wears }
    // It comes over once the penguin is there, and goes home when that is done.
    const steps = [...way, { ...here, gear }, { ...here, gear, lap, stay }, { ...here, gear }]
    return { key, steps, pets: true, pet: { ...pet, meet: way.length, part: steps.length - 1 } }
  }

  /** A new penguin, somewhere on one of its lengths. */
  #inTheWater(hangout: Hangout): Walker {
    const lengths = hangout.steps.flatMap(({ gait }, i) => (gait === "swim" ? [i] : []))
    const step = pick(lengths) - 1
    const { x, y, z } = hangout.steps[step]!
    const walker: Walker = { ...standingAt(x, y, z, 0, this.pace), outing: { hangout, step } }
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

  /** The waiter takes a pizza or a coffee from the counter to whoever has waited longest at a table, and goes back. When no pizza is
   * ready there, it fetches one from the kitchen. */
  #serve() {
    if (!this.#room.hasWaiter) return
    const found = [...this.#spots].find(([, { activity }]) => activity === "wait")
    if (!found) return
    const [waiter, post] = found
    if (waiter.rest?.seconds === Infinity) {
      if (waiter.rest.time < AT_COUNTER) return
      const guest = waiting(this.#spots, "eat", "drink")[0]
      if (!guest) return
      const table = this.#spots.get(guest)!
      const isCoffee = table.activity === "drink"
      if (isCoffee && !takeCoffee(this.#spots)) return
      const [full, empty]: Gear[] = isCoffee ? ["coffee", "emptyTray"] : ["pizza"]
      const { kitchen } = this.#plan
      const pizza = !isCoffee && kitchen ? takePizza(this.#spots) : undefined
      const start = !isCoffee && kitchen && !pizza ? kitchen : post
      const way = wayThrough(this.#plan, start, table)
      const last = way.at(-1) ?? post
      const far = Math.hypot(table.x - last.x, table.z - last.z)
      const share = Math.max(0, 1 - AT_TABLE / far)
      const beside = isCoffee
        ? { ...ahead(table, table.heading, AT_TABLE), y: last.y }
        : { x: last.x + (table.x - last.x) * share, y: last.y, z: last.z + (table.z - last.z) * share }
      const heading = Math.atan2(table.x - beside.x, table.z - beside.z)
      // The guest has a coffee by the time it stands there, and a pizza once that is on the table.
      const { ahead: before, up } = currentStep(guest)!.stay!.table!
      const puts = isCoffee ? undefined : { ...ahead(table, table.heading, before), y: table.y + up }
      const there: Step = { ...beside, gear: puts ? full : empty, stay: { pose: "stand", seconds: 1.4, heading, puts } }
      const home: Step = { ...at(post), gear: empty, stay: { pose: "stand", seconds: Infinity, heading: post.heading } }
      this.#served = { guest, there }
      const fetches: Step[] = pizza
        ? [
            {
              ...at(post),
              gear: full,
              stay: { pose: "stand", seconds: REACH.ends, heading: post.heading, takes: pizza },
            },
          ]
        : start === post
          ? []
          : [
              ...wayThrough(this.#plan, post, start).map(carrying(undefined, BRISK)),
              { ...at(start), stay: { pose: "stand", seconds: IN_KITCHEN, heading: 0 } },
            ]
      this.#errand(waiter, [
        ...fetches,
        ...[...way, ...(isSamePlace(last, beside) ? [] : [beside])].map(carrying(full, BRISK)),
        there,
        ...(start === post ? way : wayThrough(this.#plan, post, table)).toReversed().map(carrying(empty, BRISK)),
        home,
      ])
    } else if (waiter.rest && this.#served && currentStep(waiter) === this.#served.there) {
      const { guest, there } = this.#served
      if (there.stay!.puts && waiter.rest.time < REACH.there) return
      give(guest, this.#spots.get(guest)!.activity)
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

  /** The messenger of the Phone Office runs to a desk with what has been noted down at the reception, and comes back. */
  #bringNote() {
    const message = runOffice(this.#spots)
    if (!message) return
    const { messenger, post, from, to } = message
    const way = wayThrough(this.#plan, post, to)
    const last = way.at(-1) ?? post
    const heading = Math.atan2(to.x - last.x, to.z - last.z)
    const far = Math.hypot(to.x - last.x, to.z - last.z)
    const beside = { ...ahead(to, heading, -Math.min(AT_DESK, far)), y: last.y }
    const there = roundCorners([post, ...way, beside]).slice(1)
    const stay = { pose: "stand", seconds: HANDS_OVER + TURNS_AROUND } as const
    this.#errand(messenger, [
      { ...at(post), gear: "note", stay: { ...stay, heading: post.heading, takes: from } },
      ...there.map(running("note")),
      { ...beside, gear: "note", stay: { ...stay, heading, puts: notesOf(to) } },
      ...there.toReversed().slice(1).map(running()),
      { ...running()(post), stay: { pose: "stand", seconds: Infinity, heading: post.heading } },
    ])
  }

  /** Whoever hands out newspapers fetches a stack of them from the press when few are left, and the editor takes a good page there. */
  #print(seconds: number) {
    const { paperBin, paperFeed } = this.#plan
    if (!this.press || !paperBin || !paperFeed) return
    this.press.advance(seconds, this.#spots)
    for (const [walker, post] of this.#spots) {
      if (post.activity === "staff" && this.press.isShort(walker))
        this.#errand(walker, fetching(post, paperBin, wayThrough(this.#plan, post, paperBin), this.press.onDesk))
      if (post.activity === "editor" && hasGoodPage(walker))
        this.#errand(walker, bringing(post, paperFeed, wayThrough(this.#plan, post, paperFeed)))
    }
  }

  #tellStory() {
    const places = this.#plan.spots.filter(({ activity }) => activity === "listen").map((spot) => this.#keyOf(spot))
    tellStory(this.#spots, places)
  }

  /** The keeper of the Pet Shop goes to brush one of the pets now and then, but not while somebody wants to buy one. */
  #tend() {
    const { petCare = [], pets } = this.#plan
    const [keeper, post] = [...this.#spots].find(([, { activity }]) => activity === "staff") ?? []
    if (petCare.length === 0 || keeper?.rest?.seconds !== Infinity || keeper.rest.time < KEEPS_SHOP) return
    if ([...this.#spots.values()].some(({ activity }) => activity === "order")) return
    const living = pets.filter(({ round }) => !round)
    const free = petCare.flatMap((place) => {
      // The one that lives there, if it is at home and has nothing else to do.
      const home = nearest(living, place)
      const near = this.#petNear(place)
      const pet = near?.home === home ? this.residents.get(near.key)! : undefined
      const isIdle = pet?.playing === undefined && (home.roams !== undefined || pet?.route.length === 0)
      return pet && isIdle && isClear(this, pet, [place]) ? [{ place, near: near! }] : []
    })
    if (free.length === 0) return
    const { place, near } = pick(free)
    const beside = { ...ahead(place, place.heading, PET_DISTANCE), y: 0 }
    const way = wayThrough(this.#plan, post!, beside)
    const stay: Stay = { pose: "pet", seconds: BRUSHES, heading: place.heading + Math.PI, bubble: "❤️", pet: [place] }
    const steps = [...way, beside, { ...beside, stay }, beside, ...way.toReversed()].map((step): Step =>
      Object.assign({ gear: "brush" as const }, step),
    )
    steps.push({ ...at(post!), stay: { pose: "stand", seconds: Infinity, heading: post!.heading } })
    this.#errand(keeper, steps, { ...near, meet: way.length, part: way.length + 2 })
  }

  /** In a shop, those that live in the hutch go by the paths, and not through its walls. */
  protected override petWay(pet: Pet, to: Point3): Point3[] {
    const isNear = Math.hypot(to.x - pet.x, to.z - pet.z) < NEARBY
    if (!this.#room.sellsPets || pet.home!.y < IN_HUTCH || isNear) return []
    return keepingRight(pet, wayThrough(this.#plan, pet, to))
  }

  /** Sends somebody who belongs to the room off at once, on a way that ends where it began, to a pet if there is one. */
  #errand(walker: Walker, steps: Step[], pet?: Resident) {
    walker.outing = { hangout: { ...walker.outing!.hangout, steps, pet }, step: -1 }
    walker.rest = undefined
    this.onward(walker)
  }

  #way(from: Point3, to?: Point3): Step[] {
    const { aisle, mat, ladder, rigging } = this.#plan
    if (ladder) {
      const [before, foot, top] = ladder as [Point3, Point3, Point3]
      if (isSamePlace(from, top)) return [climbing(foot), before, ...this.#way(before, to)]
      if (to && isSamePlace(to, top)) return [...this.#way(from, before), before, foot, climbing(top)]
    }
    if (rigging) {
      const [deck, nest] = [rigging[0]!, rigging.at(-1)!]
      if (isSamePlace(from, nest)) return [...comeDown(rigging), ...this.#way(deck, to)]
      if (to && isSamePlace(to, nest)) return [...this.#way(from, deck), deck, ...goAloft(rigging)]
    }
    const way = wayThrough(this.#plan, from, to)
    // Whoever comes in from the snow shakes it off, unless somebody else is at that.
    if (mat && to && isSamePlace(from, aisle[0]!) && !this.all.some((walker) => isYetToShake(walker, mat)))
      return overMat(this.#plan, way).map((point): Step => (point === mat ? shaking(mat) : point))
    if (this.shaft) return this.shaft.ridden(way)
    return this.#room.hasEscalators ? ridden(from, way) : way
  }

  /** The way out by either door or up a ladder, or none for somebody who found nothing to do and is still out of sight there. Nobody
   * climbs with something in its flippers. */
  #leaving(from: Point3, hasJustCome: boolean, bought?: Gear): Hangout {
    const { backDoor, ladder } = this.#plan
    const other = backDoor ?? ladder?.[2]
    if (hasJustCome && other && isSamePlace(from, other)) return this.#away([], bought, other)
    const takesOther = ladder ? !bought && this.#takesLadder() : Math.random() < 0.5
    const out = !hasJustCome && takesOther ? other : undefined
    return this.#away(this.#way(from, out), bought, out)
  }

  /** Whether the next one to come or go does so by the ladder, on which there is room for one. */
  #takesLadder(): boolean {
    return !this.all.some(isClimber) && Math.random() < LADDER.share
  }

  /** The way out, with what it takes home, and a break out of sight. */
  #away(way: Step[], gear?: Gear, { x, y, z } = this.#plan.aisle[0]!): Hangout {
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
    const isOver = now >= SONG
    const hasPlayed = [...this.#spots].some(
      ([{ rest }, { activity }]) => rest && activityEntry(activity).between === "bow",
    )
    for (const [{ rest }, { activity }] of this.#spots) {
      const { pose, between } = activityEntry(activity)
      // Whoever waits for its food claps too.
      if (activity === "eat" && rest?.seconds === Infinity) rest.pose = isOver && hasPlayed ? "clap" : "sit"
      if (!rest || !between) continue
      rest.pose = isOver && hasPlayed ? between : pose
      if (this.#knowsWhen.has(rest)) continue
      this.#knowsWhen.add(rest)
      // Whoever comes in the second half of a song and its applause stays for the next one too.
      const songs = 1 + Math.floor(Math.random() * (between === "bow" ? 4 : 2)) + Math.round(now / (SONG + APPLAUSE))
      const goes = Math.random() * (APPLAUSE - 3)
      rest.seconds = rest.time + songs * (SONG + APPLAUSE) - now - goes
    }
  }

  /** Whether somebody is still there, delighted with what it has dug up. */
  #isMarveling({ x, z }: Spot): boolean {
    return this.all.some(
      (walker) => currentStep(walker)?.stay?.pose === "marvel" && walker.toX === x && walker.toZ === z,
    )
  }

  #freeSpot(activity: Activity, not?: Spot, next?: Activity): Spot | undefined {
    const taken = new Set(this.#spots.values())
    const free = this.#plan.spots.filter(
      (spot) => spot.activity === activity && !isAgain(spot, not) && !taken.has(spot) && !this.#isMarveling(spot),
    )
    if (activity === "stash" && !this.oreCart!.isHere) return undefined
    if (activity === "crowsNest" && this.all.some(isClimber)) return undefined // whoever comes down has the ladder first
    if (activity === "fetch" && !free.some((spot) => this.#petNear(spot, true))) return undefined
    if (isOrder(activity) && (next === "drink" || next === "lunch" || next === "eat")) {
      // It is only sold to as many as have a seat for it.
      const buyers = [...taken].filter((spot) => spot.activity === activity)
      const seats = this.#plan.spots.filter((spot) => spot.activity === next && !taken.has(spot))
      if (seats.length <= buyers.length) return undefined
    }
    const isAccompanied = free.filter((spot) => this.#opposite.has(spot) && this.#at(this.#opposite.get(spot)!))
    return free.length > 0 ? pick(isAccompanied.length > 0 ? isAccompanied : free) : undefined
  }

  /**
   * The pet that lives nearest to a spot and that nobody else is out to play with, if possible one that isn't busy with its
   * toy. For some things it has to be one of the play floor.
   */
  #petNear(spot: Point3, isOnFloor = false): Pick<Resident, "key" | "home"> | undefined {
    const wanted = new Set(this.all.map(({ outing }) => outing?.hangout.pet?.key))
    const all = [...this.residents].flatMap(([key, pet]) => {
      const { home, playing } = pet
      if (!home || home.round || wanted.has(key) || (isOnFloor && !home.roams) || isMovingIn(pet)) return []
      return [{ key, home, isPlaying: playing !== undefined }]
    })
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

/** Holding up amber where that was dug up, turned away from the tool that stands there. */
const finding = (place: Point3, heading: number): Step => ({
  ...at(place),
  gear: "amber",
  stay: {
    pose: "marvel",
    seconds: DELIGHTED,
    heading: heading - 1,
    bubble: "✨",
    takes: { ...ahead(place, heading - 0.6, 0.38), y: place.y },
  },
})

/** Shaking off the snow on the mat. */
const shaking = ({ heading, ...mat }: Point3 & { heading: number }): Step => ({
  ...mat,
  stay: { pose: "shiver", seconds: SHAKES, heading, color: SNOW },
})

/** Whether somebody is on the mat or on the way there. */
const isYetToShake = ({ outing }: Walker, mat: Point3) =>
  outing?.hangout.steps.slice(Math.max(0, outing.step)).some((step) => step.stay && isSamePlace(step, mat)) === true

/**
 * The nearest spot for the same thing, or for what the other one does, that faces a spot and that it faces, or is
 * beside it, if that is something for two.
 */
function opposite(spot: Spot, spots: readonly Spot[]): Spot | undefined {
  const { forTwo, other: does = spot.activity } = activityEntry(spot.activity)
  if (!forTwo) return undefined
  const looksAt = (from: Spot, to: Spot) =>
    Math.cos(from.heading - Math.atan2(to.x - from.x, to.z - from.z)) > Math.cos(FACING.past)
  const far = (other: Spot) => Math.hypot(other.x - spot.x, other.y - spot.y, other.z - spot.z)
  return spots
    .filter((other) => other !== spot && other.activity === does && far(other) < FACING.far)
    .filter((other) => forTwo === "beside" || (looksAt(spot, other) && looksAt(other, spot)))
    .toSorted((a, b) => far(a) - far(b))[0]
}

/** Whether a spot is the one that somebody leaves, or beside it before the same storyteller. */
const isAgain = (spot: Spot, last?: Spot) =>
  spot === last || (spot.activity === "listen" && last?.activity === "listen")

/** Whether one gets something there to take to where it is eaten or read. */
const isOrder = (activity: Activity) =>
  activity === "order" || activity === "buyLunch" || activity === "vend" || activity === "rummage"

/** What somebody puts on before it comes, for the first thing it will do that needs something, unless it gets that there. */
const dressFor = (todo: readonly Activity[]) =>
  todo.includes("helmet") ? undefined : todo.map((each) => activityEntry(each).wears).find(Boolean)

/** A hop from one place to another, so high over the higher one. */
const hopOver = (from: Point3, to: Point3, high: number): Step[] => [
  { x: (from.x + to.x) / 2, y: Math.max(from.y, to.y) + high, z: (from.z + to.z) / 2, gait: "hop", speed: 2 },
  { ...to, gait: "hop", speed: 2 },
]

/** Whether somebody is on a ladder or on the way to one. */
const isClimber = ({ outing }: Walker) =>
  outing?.hangout.steps.slice(Math.max(0, outing.step)).some(({ gait }) => gait === "climb")

const climbing = (to: Point3): Step => ({ ...to, gait: "climb", speed: LADDER.speed })

const at = ({ x, y, z }: Point3): Point3 => ({ x, y, z })

const carrying =
  (gear?: Gear, speed?: number) =>
  ({ x, y, z }: Point3): Step => ({ x, y, z, gear, speed })

/** How much of the way before and after a corner is cut off, in tiles. */
const CUTS = 0.25

/** The same way with its corners rounded, so that somebody who runs along it doesn't turn too far at once. */
function roundCorners(points: Point3[]): Point3[] {
  const way = points.filter((point, i) => i === 0 || !isSamePlace(point, points[i - 1]!)) // where one way meets another
  return way.flatMap((point, i) => {
    if (i === 0 || i === way.length - 1) return [point]
    const [from, to] = [way[i - 1]!, way[i + 1]!].map((other) => {
      const share = Math.min(0.5, CUTS / Math.hypot(other.x - point.x, other.z - point.z))
      return { x: point.x + (other.x - point.x) * share, y: point.y, z: point.z + (other.z - point.z) * share }
    }) as [Point3, Point3]
    const middle = { x: (from.x + to.x) / 4 + point.x / 2, y: point.y, z: (from.z + to.z) / 4 + point.z / 2 }
    return [from, middle, to]
  })
}

const running =
  (gear?: Gear) =>
  ({ x, y, z }: Point3): Step => ({ x, y, z, gear, speed: RUNS })

const pushing =
  (gear: Gear) =>
  ({ x, y, z }: Point3): Step => ({ x, y, z, gait: "cart", gear })

/** What a penguin on a break is doing. */
export const AWAY = "away"

const isAway = ({ rest, outing }: Walker) => rest !== undefined && outing!.hangout.key === AWAY
