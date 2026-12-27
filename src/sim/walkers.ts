import { Cast, currentStep, keepRight, pick, PET_DISTANCE, type Rest, standingAt, type Walker } from "./cast"
import { Crew, isBoatTrip } from "./crew"
import { Match } from "./hockey"
import type { Thing } from "./layout"
import { LiftRides } from "./lift"
import { PET_COLORS, petAt } from "./pets"
import type { Hangout, Point3, Step } from "./plan"
import type { Pose } from "./pose"
import { isTour, type Route, Tour } from "./tour"

/** How much penguins like to step on a tile. 0 means they can't. */
export type Appeal = (x: number, z: number) => number

const STEPS = [
  [1, 0],
  [0, 1],
  [-1, 0],
  [0, -1],
] as const
/** One penguin in fifty has a pet with it. */
const PET_CHANCE = 1 / 50
const REST_CHANCE = 0.12
/** What penguins do when they stop, and for how many seconds. */
const RESTS = { stand: 3, wave: 2, sit: 8, dance: 8, throw: 2.5 } satisfies Partial<Record<Pose, number>>
/** The nearest and farthest that a snowball is thrown, in tiles. */
const THROW_REACH = [1.5, 6] as const
/** The chance, at each tile, that a penguin sets off for an outdoor place. */
const OUTING_CHANCE = 0.05
/** The chance that a new penguin starts out already busy at one. */
const START_OUT_CHANCE = 0.5
/** How many tiles away a place can be for a penguin to set off for it. */
export const LONGEST_TRIP = 14
/** How many can be on their way to one place at a time when another sets off for it by itself. More can be called there. */
export const CROWD = 3
/** How far to its right a penguin walks to let one that comes toward it pass. */
const ASIDE = 0.16
/** How fast it steps aside for that, in tiles a second. */
const SIDEWAYS = 0.5
/** How near another penguin that is out at something may be to a tile that one wants to stroll to. */
const ROOM = 0.45
const NO_TOUR: Route = { tiles: [], stops: new Map() }
/** Seconds to wait when another penguin stands where it wants to go. */
const WAIT = 1

/** The penguins on the island, who stroll from tile to tile and now and then set off for something to do. */
export class Walkers extends Cast {
  readonly #reach: number
  readonly #appealAt: Appeal
  /** The appeal of every tile that was asked about, since they never change; NaN for the others. */
  readonly #appeals: Float32Array
  readonly #heightAt: (x: number, z: number) => number
  #hangouts: readonly Hangout[] = []
  #crew = new Crew(0)
  #match = new Match()
  #tour = new Tour(NO_TOUR)
  /** For each tile a place is entered from, how many steps every tile is from it. */
  readonly #distances = new Map<string, Int32Array>()

  /** `reach` is how far the tiles go from the middle of the island, to every side, and `heightAt` how high each is. */
  constructor(reach: number, appeal: Appeal, heightAt: (x: number, z: number) => number = () => 0) {
    super()
    this.#reach = reach
    this.#appealAt = appeal
    this.#appeals = new Float32Array((2 * reach + 1) ** 2).fill(NaN)
    this.#heightAt = heightAt
  }

  /**
   * Call once, at the start: puts so many penguins on the island, and says what there is to do outdoors. A ride of the
   * boat, if there is one, takes `rideSeconds`, hockey is played at the `rink`, and the guided `tour` goes its way.
   */
  settle(count: number, hangouts: readonly Hangout[] = [], rideSeconds = 0, rink?: Thing, tour: Route = NO_TOUR) {
    this.#crew = new Crew(rideSeconds)
    this.#match = new Match(rink)
    this.#tour = new Tour(tour)
    this.together = [this.#crew, this.#match, this.#tour, new LiftRides()]
    this.#hangouts = hangouts
    this.house(hangouts)
    for (const hangout of hangouts)
      if (hangout.door && !this.#distances.has(doorKey(hangout)))
        this.#distances.set(doorKey(hangout), this.#distancesTo(hangout.door))
    const free = this.#freeTiles()
    while (this.all.length < count && free.length > 0) {
      const heading = Math.random() * Math.PI * 2
      const start = this.#startingOuting()
      if (start) {
        this.all.push(this.atStep(start.hangout, start.step))
        continue
      }
      const [[x, z]] = free.splice(Math.floor(Math.random() * free.length), 1) as [[number, number]]
      const rest: Rest = { pose: "stand", time: Math.random() * RESTS.stand, seconds: RESTS.stand, distance: 0 }
      const y = this.#heightAt(x, z)
      const behind = { x: x - Math.sin(heading) * PET_DISTANCE, y, z: z - Math.cos(heading) * PET_DISTANCE, heading }
      const pet = Math.random() < PET_CHANCE ? petAt(behind, Math.floor(Math.random() * PET_COLORS)) : undefined
      this.all.push({ ...standingAt(x, y, z, heading, this.pace), rest, pet })
    }
    this.#match.advance(0, this.all)
    this.meet()
  }

  /** How many seconds ago the Dock's boat left for a ride, while it is out. Those aboard are where it is. */
  get sailing(): number | undefined {
    return this.#crew.sailing
  }

  /** Where the puck of the hockey match is, while anyone plays. */
  get puck(): Point3 | undefined {
    return this.#match.puck
  }

  override advance(seconds: number) {
    for (const walker of this.all) this.#stepAside(walker, seconds)
    super.advance(seconds)
  }

  /** Between two tiles it goes up or down one step after another. */
  override locate(walker: Walker, at: Point3) {
    super.locate(walker, at)
    const isOnTiles = walker.fromY !== walker.toY && !walker.outing
    if (isOnTiles || (walker.rest?.seconds === Infinity && currentStep(walker)?.stay?.tour))
      at.y = this.#heightAt(at.x, at.z)
  }

  /** Keeps to the right while another penguin comes toward it from tile to tile, and else to the middle. */
  #stepAside(walker: Walker, seconds: number) {
    const isMeeting = isStrolling(walker) && this.all.some((other) => isNear(walker, other) && isPassing(walker, other))
    keepRight(walker, isMeeting ? ASIDE : 0, SIDEWAYS * seconds)
  }

  /** Rests, sets off for a place, or picks the next step: usually straight on or along a path, seldom back. */
  protected decide(walker: Walker, aheadX: number, aheadZ: number) {
    const { toX: x, toZ: z, outing } = walker
    walker.length = 1
    if (outing) {
      const { door } = outing.hangout
      // Without the boat or the guide there, it strolls on.
      if (this.#hasLeft(outing.hangout)) walker.outing = undefined
      else if (door!.x === x && door!.z === z) return this.onward(walker)
    } else if (Math.random() < OUTING_CHANCE) this.#setOff(walker)
    else if (Math.random() < REST_CHANCE && this.#isRoomy(walker)) return this.#rest(walker)
    const distances = walker.outing && this.#distances.get(doorKey(walker.outing.hangout))
    let best = 0
    for (const [dx, dz] of STEPS) {
      const appeal = this.#appeal(x + dx, z + dz)
      if (appeal === 0 || this.#isTaken(x + dx, z + dz, walker, Math.atan2(dx, dz))) continue
      const turn = dx * aheadX + dz * aheadZ // 1 is straight on, -1 is back
      let wish = Math.random() * appeal * (turn > 0 ? 3 : turn < 0 ? 0.2 : 1)
      // On the way somewhere, any step closer beats every other.
      if (distances && distances[this.#index(x + dx, z + dz)]! < distances[this.#index(x, z)]!) wish += 100
      if (wish <= best) continue
      best = wish
      walker.toX = x + dx
      walker.toZ = z + dz
      walker.toY = this.#heightAt(x + dx, z + dz)
      walker.heading = Math.atan2(dx, dz)
    }
  }

  /**
   * Picks something to do nearby that nobody else is doing or about to do. So that they don't crowd its door, none sets
   * off for a place that a few are on their way to. Penguins walking a pet only go where pets are welcome.
   */
  #setOff(walker: Walker) {
    const here = this.#index(walker.toX, walker.toZ)
    const onTheirWay = this.all.flatMap(({ outing }) => (outing?.step === -1 ? [doorKey(outing.hangout)] : []))
    const choices = this.#freeHangouts().filter((hangout) => {
      const steps = hangout.door && this.#distances.get(doorKey(hangout))![here]!
      const crowd = onTheirWay.filter((door) => door === doorKey(hangout)).length
      return (
        steps !== undefined && steps >= 0 && steps <= LONGEST_TRIP && crowd < CROWD && (hangout.pets || !walker.pet)
      )
    })
    if (choices.length > 0) this.#goTo(walker, pick(choices))
  }

  #goTo(walker: Walker, hangout: Hangout) {
    walker.outing = { hangout, step: -1 }
    walker.pace = hangout.pace ?? this.pace
  }

  protected override onward(walker: Walker) {
    const { hangout, step } = walker.outing!
    const { steps, door } = hangout
    if (steps[step]?.stay) walker.pace = this.pace // it was in a hurry only to get there
    const next = steps[step + 1]
    // Only the door itself has to be free. Two who are done at once by the same door would else wait for each other.
    const isDoor = door !== undefined && step + 1 === steps.length - 1
    const isThere = (other: Walker) => other !== walker && other.toX === next!.x && other.toZ === next!.z
    if ((isDoor || next?.alone) && this.all.some(isThere))
      walker.rest = { pose: "stand", time: 0, seconds: WAIT, distance: 0 }
    else super.onward(walker)
  }

  /** Back to strolling, except from somewhere it can't walk away from: there it starts over. */
  protected finish(walker: Walker) {
    if (walker.outing!.hangout.door) {
      walker.outing = undefined
      walker.pace = this.pace
      walker.length = 1
    } else {
      walker.outing!.step = -1
      this.onward(walker)
    }
  }

  /**
   * Whether a penguin is in nobody's way on its tile: not in a doorway, nor where others can only get by over that, nor
   * next to one that is passing it.
   */
  #isRoomy(walker: Walker): boolean {
    const { toX: x, toZ: z } = walker
    if (this.#distances.has(`${x},${z}`) || this.#isTaken(x, z, walker)) return false
    return STEPS.every(([dx, dz]) => this.#appeal(x + dx, z + dz) > 0)
  }

  /** Stops to do something. A snowball needs another penguin to throw it at. */
  #rest(walker: Walker) {
    const poses = Object.keys(RESTS) as (keyof typeof RESTS)[]
    const pose = poses[Math.floor(Math.random() * poses.length)]!
    walker.rest = { pose, time: 0, seconds: RESTS[pose], distance: 0 }
    if (pose !== "throw") return
    const [near, far] = THROW_REACH
    for (const other of this.all) {
      const dx = other.toX - walker.toX
      const dz = other.toZ - walker.toZ
      const distance = Math.hypot(dx, dz)
      if (distance < near || distance > far) continue
      walker.heading = Math.atan2(dx, dz)
      walker.rest.distance = distance
      return
    }
    walker.rest.pose = "wave"
    walker.rest.seconds = RESTS.wave
  }

  /** How many steps each tile is from a tile, or -1 where there is no way. */
  #distancesTo({ x, z }: { x: number; z: number }): Int32Array {
    const distances = new Int32Array((2 * this.#reach + 1) ** 2).fill(-1)
    if (this.#appeal(x, z) === 0) return distances
    distances[this.#index(x, z)] = 0
    const queue = [[x, z] as const]
    for (const [fromX, fromZ] of queue) {
      for (const [dx, dz] of STEPS) {
        const [nextX, nextZ] = [fromX + dx, fromZ + dz]
        if (this.#appeal(nextX, nextZ) === 0 || distances[this.#index(nextX, nextZ)] !== -1) continue
        distances[this.#index(nextX, nextZ)] = distances[this.#index(fromX, fromZ)]! + 1
        queue.push([nextX, nextZ])
      }
    }
    return distances
  }

  /** How many are at each place or on their way there, with or without those who are about to leave. */
  #crowds(withLeaving: boolean): Map<string, number> {
    const crowds = new Map<string, number>()
    for (const { outing } of this.all) {
      const { place, steps } = outing?.hangout ?? {}
      if (!place || (!withLeaving && isLeaving(steps!, outing!.step))) continue
      crowds.set(place.name, (crowds.get(place.name) ?? 0) + 1)
    }
    return crowds
  }

  /** What there is to do where there are too few, unless somebody is at it. */
  #wanting(): Hangout[] {
    const crowds = this.#crowds(false)
    return this.#freeHangouts().filter(({ place }) => place && (crowds.get(place.name) ?? 0) < place.headcount[0])
  }

  /** Where there are too few, the nearest penguin that isn't out to do anything yet goes there. */
  protected override everySecond() {
    const wanting = this.#wanting().filter(({ door }) => door)
    if (wanting.length > 0) this.#send(pick(wanting))
  }

  /** The nearest penguin that isn't out to do anything yet comes, unless the boat or the tour has left. */
  protected call(key: string) {
    const hangout = this.#freeHangouts().find((each) => each.key === key)
    if (hangout && !this.#hasLeft(hangout)) this.#send(hangout)
  }

  /** Whether this is a trip of the boat or the tour, which is out. */
  #hasLeft(hangout: Hangout): boolean {
    return (this.sailing !== undefined && isBoatTrip(hangout)) || (this.#tour.isOut && isTour(hangout))
  }

  #send(hangout: Hangout) {
    const distances = this.#distances.get(doorKey(hangout))!
    let nearest: { walker: Walker; steps: number } | undefined
    for (const walker of this.all) {
      const steps = distances[this.#index(walker.toX, walker.toZ)]!
      if (walker.outing || steps < 0 || (walker.pet && !hangout.pets)) continue
      if (!nearest || steps < nearest.steps) nearest = { walker, steps }
    }
    if (nearest) this.#goTo(nearest.walker, hangout)
  }

  /** For a new penguin: a free place that can't be walked to, or where there are too few, else sometimes another. */
  #startingOuting(): { hangout: Hangout; step: number } | undefined {
    const canStart = (hangout: Hangout) => startsOf(hangout).length > 0
    const wanted = this.wanted()
    const company = this.#freeHangouts().find(({ key }) => wanted.has(key))
    if (company) return { hangout: company, step: company.steps.findIndex(({ stay }) => stay?.company !== undefined) }
    const free = this.#freeHangouts().filter(canStart)
    const stranded = free.filter((hangout) => !hangout.door)
    const wanting = stranded.length > 0 ? stranded : this.#wanting().filter(canStart)
    const choices = wanting.length > 0 ? wanting : Math.random() < START_OUT_CHANCE ? free : []
    if (choices.length === 0) return undefined
    const hangout = pick(choices)
    return { hangout, step: pick(startsOf(hangout)) }
  }

  /** What nobody is doing or about to do, where there may be one more. */
  #freeHangouts(): Hangout[] {
    const taken = new Set(this.all.map(({ outing }) => outing?.hangout))
    const crowds = this.#crowds(true)
    const isFull = ({ place }: Hangout) => place !== undefined && (crowds.get(place.name) ?? 0) >= place.headcount[1]
    return this.#hangouts.filter((hangout) => !taken.has(hangout) && !this.traces.has(hangout.key) && !isFull(hangout))
  }

  /**
   * Whether another penguin is on a tile or on its way there, or out at something right by it. One that comes the other
   * way is let past instead: a penguin at the tile next to it would go that way at a `heading`.
   */
  #isTaken(x: number, z: number, by?: Walker, heading?: number): boolean {
    return this.all.some(
      (other) =>
        other !== by &&
        Math.hypot(other.toX - x, other.toZ - z) < ROOM &&
        !(heading !== undefined && isStrolling(other) && Math.cos(other.heading - heading) < -0.9),
    )
  }

  #appeal(x: number, z: number): number {
    if (Math.abs(x) > this.#reach || Math.abs(z) > this.#reach) return 0
    const tile = this.#index(x, z)
    if (Number.isNaN(this.#appeals[tile])) this.#appeals[tile] = this.#appealAt(x, z)
    return this.#appeals[tile]!
  }

  #index(x: number, z: number): number {
    return (z + this.#reach) * (2 * this.#reach + 1) + x + this.#reach
  }

  #freeTiles(): [x: number, z: number][] {
    const across = 2 * this.#reach + 1
    const tiles = Array.from({ length: across ** 2 }, (_, i): [number, number] => [
      (i % across) - this.#reach,
      Math.floor(i / across) - this.#reach,
    ])
    return tiles.filter(([x, z]) => this.#appeal(x, z) > 0 && !this.#isTaken(x, z))
  }
}

/** The steps a new penguin can be busy at: not out of sight, halfway through making something, or in line for the lift. */
const startsOf = ({ steps }: Hangout) =>
  steps.flatMap(({ stay, ball }, i) => (stay && !stay.hidden && !stay.lift && ball === undefined ? [i] : []))

/** Whether a penguin at this step has done all it stops for. One that never stops, as in the half-pipe, is there to the end. */
const isLeaving = (steps: readonly Step[], step: number) => {
  const last = steps.findLastIndex(({ stay }) => stay)
  return last >= 0 && step > last
}

/** Whether it is on its way from tile to tile, by itself or on the tour. */
const isStrolling = ({ rest, outing }: Walker) =>
  rest ? rest.pose === "walk" || rest.pose === "lead" : (outing?.step ?? -1) < 0

/** Whether two penguins walk toward each other or past each other, each from tile to tile. */
const isPassing = (walker: Walker, other: Walker) =>
  other !== walker && isStrolling(other) && Math.cos(other.heading - walker.heading) < -0.9

/** Whether two penguins are close enough to step aside for each other. */
const isNear = (a: Walker, b: Walker) => Math.abs(a.toX - b.fromX) + Math.abs(a.toZ - b.fromZ) < 1.6

/** Places entered from the same tile share how far everything is from it. */
const doorKey = ({ door }: Hangout) => (door ? `${door.x},${door.z}` : "")
