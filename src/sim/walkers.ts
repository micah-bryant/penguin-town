import { Crew, isBoatTrip } from "./crew"
import { Match } from "./hockey"
import type { Thing } from "./layout"
import { hop, land, movePet, type Pet, PET_COLORS, petAt, turnPet, waitAtHome } from "./pets"
import type { Direction, Hangout, Point3, Stay, Step, Trace } from "./plan"
import { type Pose, RALLY } from "./pose"

/** A penguin strolling from tile to tile, or out at a place. */
export interface Walker {
  /** Where it is leaving: a tile, or somewhere at an outdoor place, with the height there. */
  fromX: number
  fromZ: number
  fromY: number
  /** Where it is going; the same place while it rests. */
  toX: number
  toZ: number
  toY: number
  /**
   * Which way the surface it rides faces where it is leaving and where it is going, straight up unless riding a ramp or
   * a slope. It leans from one to the other on the way.
   */
  fromNormal: Direction
  toNormal: Direction
  /** How far that is: 1 for a step to the next tile. */
  length: number
  /** How far it has gone, 0 to 1. */
  progress: number
  /** Tiles walked in all, which keeps its waddle in step from one stretch to the next. */
  walked: number
  /** The direction it faces. */
  heading: number
  /** How far it has stepped aside from the line it walks along, to let others pass. */
  asideX: number
  asideZ: number
  /** What it stopped to do, if anything. */
  rest?: Rest | undefined
  /** Tiles per second, when walking. */
  readonly speed: number
  /** The pet with it, if any, which trots along behind: its own, or one that lives at the Pet Park. */
  pet?: Pet | undefined
  /** The outdoor place it is going to or is at, and which of its steps it is on: -1 while still on the way there. */
  outing?: { hangout: Hangout; step: number } | undefined
}

export interface Rest {
  pose: Pose
  /** Seconds since it started, and how long it lasts. */
  time: number
  seconds: number
  /** How far away what it throws a snowball at is. */
  distance: number
  /** How high above its feet the snowball hits, when the place it is at says so. */
  hitUp?: number | undefined
}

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
/** How far behind a penguin its pet stays, in tiles. */
export const PET_DISTANCE = 0.36
/** Where a pet sits in a penguin's lap: how far in front of its middle, and how high; and how fast it gets there. */
const LAP = { ahead: 0.2, up: 0.08, speed: 3 }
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
/** How many penguins can be on their way to one place at a time. */
export const CROWD = 3
/** How far to its right a penguin walks to let one that comes toward it pass, and how fast it steps aside. */
const ASIDE = { far: 0.16, speed: 0.5 }
/** How near another penguin that is out at something may be to a tile that one wants to stroll to. */
const ROOM = 0.45
/** How long what a penguin leaves in the snow stays there, in seconds, and how long of that it takes to melt. */
export const TRACE = { lasts: 50, melts: 3 }
/** Seconds to wait when another penguin stands where it wants to go. */
const WAIT = 1

export class Walkers {
  all: Walker[] = []
  readonly #reach: number
  readonly #appeal: Appeal
  readonly #heightAt: (x: number, z: number) => number
  #hangouts: readonly Hangout[] = []
  /** The pets that live at the Pet Park, by the key of what each waits there for. */
  readonly residents = new Map<string, Pet>()
  /** What has been left in the snow, by the key of what was done there. */
  readonly traces = new Map<string, Trace>()
  /** Seconds gone by, for what several penguins do in time with each other. */
  clock = 0
  #crew = new Crew(0)
  #match = new Match()
  /** For each tile a place is entered from, how many steps every tile is from it. */
  readonly #distances = new Map<string, Int32Array>()

  /** `reach` is how far the tiles go from the middle of the island, to every side, and `heightAt` how high each is. */
  constructor(reach: number, appeal: Appeal, heightAt: (x: number, z: number) => number = () => 0) {
    this.#reach = reach
    this.#appeal = appeal
    this.#heightAt = heightAt
  }

  /**
   * Call once, at the start: puts so many penguins on the island, and says what there is to do outdoors. A ride of the
   * boat, if there is one, takes `rideSeconds`, and hockey is played at the `rink`, if there is one.
   */
  settle(count: number, hangouts: readonly Hangout[] = [], rideSeconds = 0, rink?: Thing) {
    this.#crew = new Crew(rideSeconds)
    this.#match = new Match(rink)
    this.#hangouts = hangouts
    for (const hangout of hangouts) {
      const { key, door, pet } = hangout
      if (pet) this.residents.set(key, petAt(pet.home, this.residents.size % PET_COLORS, pet.home))
      if (door && !this.#distances.has(doorKey(hangout))) this.#distances.set(doorKey(hangout), this.#distancesTo(door))
    }
    const free = this.#freeTiles()
    while (this.all.length < count && free.length > 0) {
      const speed = 0.6 + Math.random() * 0.5
      const heading = Math.random() * Math.PI * 2
      const start = this.#startingOuting()
      if (start) {
        this.all.push(this.#atStep(start.hangout, start.step, speed))
        continue
      }
      const [[x, z]] = free.splice(Math.floor(Math.random() * free.length), 1) as [[number, number]]
      const rest: Rest = { pose: "stand", time: Math.random() * RESTS.stand, seconds: RESTS.stand, distance: 0 }
      const y = this.#heightAt(x, z)
      const behind = { x: x - Math.sin(heading) * PET_DISTANCE, y, z: z - Math.cos(heading) * PET_DISTANCE, heading }
      const pet = Math.random() < PET_CHANCE ? petAt(behind, Math.floor(Math.random() * PET_COLORS)) : undefined
      this.all.push({ ...standingAt(x, y, z, heading, speed), rest, pet })
    }
    this.#match.advance(0, this.all)
  }

  /** How many seconds ago the Dock's boat left for a ride, while it is out. Those aboard are where it is. */
  get sailing(): number | undefined {
    return this.#crew.sailing
  }

  /** Where the puck of the hockey match is, while anyone plays. */
  get puck(): Point3 | undefined {
    return this.#match.puck
  }

  advance(seconds: number) {
    this.clock += seconds
    this.#melt(seconds)
    const out = new Set(this.all.map(({ pet }) => pet))
    for (const pet of this.residents.values()) if (!out.has(pet)) waitAtHome(pet, seconds)
    this.#crew.advance(seconds, this.all)
    this.#match.advance(seconds, this.all)
    for (const walker of this.all) {
      this.#advance(walker, seconds)
      if (walker.pet) this.#bringPet(walker, walker.pet, seconds)
    }
  }

  /** What was left in the snow goes in the end, once nobody is at it. */
  #melt(seconds: number) {
    const busy = new Set(this.all.map(({ outing }) => outing && outing.step >= 0 && outing.hangout.key))
    for (const [key, trace] of this.traces) {
      if (busy.has(key)) continue
      trace.age += seconds
      if (trace.age > TRACE.lasts) this.traces.delete(key)
    }
  }

  #advance(walker: Walker, seconds: number) {
    this.#stepAside(walker, seconds)
    if (walker.rest) {
      walker.rest.time += seconds
      if (walker.rest.time < walker.rest.seconds) return
      walker.rest = undefined
      if (walker.outing && walker.outing.step >= 0) this.#onward(walker)
      return
    }
    const step = currentStep(walker)
    const distance = (step?.speed ?? walker.speed) * seconds
    walker.progress += distance / walker.length
    walker.walked += distance
    if (walker.progress >= 1) this.#arrive(walker)
  }

  /** Keeps to the right while another penguin comes toward it from tile to tile, and else back to the middle. */
  #stepAside(walker: Walker, seconds: number) {
    const isMeeting = isStrolling(walker) && this.all.some((other) => isNear(walker, other) && isPassing(walker, other))
    const far = isMeeting ? ASIDE.far : 0
    const [toX, toZ] = [-Math.cos(walker.heading) * far - walker.asideX, Math.sin(walker.heading) * far - walker.asideZ]
    const left = Math.hypot(toX, toZ)
    const share = left > 0 ? Math.min(1, (ASIDE.speed * seconds) / left) : 0
    walker.asideX += toX * share
    walker.asideZ += toZ * share
  }

  /**
   * Moves the pet: into the lap or along the way it has of its own at this step, or else after the penguin as if on a
   * leash. On open snow that cuts corners; at a place it goes the way the penguin went.
   */
  #bringPet(walker: Walker, pet: Pet, seconds: number) {
    const { fromX, fromY, fromZ, toX, toY, toZ, progress, heading, rest } = walker
    const at = {
      x: fromX + (toX - fromX) * progress + walker.asideX,
      y: fromY + (toY - fromY) * progress,
      z: fromZ + (toZ - fromZ) * progress + walker.asideZ,
    }
    const step = currentStep(walker)
    if (step?.lap) {
      if (rest || step.gait) movePet(pet, seconds, { ...inLap(at, heading), slide: LAP.speed })
      return turnPet(pet, heading, seconds)
    }
    const moved = rest && step?.stay?.pet ? movePet(pet, seconds) : movePet(pet, seconds, at, PET_DISTANCE)
    const isPlaying = rest?.pose === "pet"
    if (isPlaying) walker.heading = headingTo(at, pet)
    if (moved) return
    turnPet(pet, headingTo(pet, at), seconds)
    if (isPlaying) hop(pet, seconds)
    else land(pet, seconds)
  }

  /** Rests, sets off for a place, or picks the next step: usually straight on or along a path, seldom back. */
  #arrive(walker: Walker) {
    const { toX: x, toZ: z } = walker
    const aheadX = x - walker.fromX
    const aheadZ = z - walker.fromZ
    walker.fromX = x
    walker.fromZ = z
    walker.fromY = walker.toY
    walker.fromNormal = walker.toNormal
    walker.progress = 0
    const { outing } = walker
    if (outing && outing.step >= 0) {
      const { stay, mark } = currentStep(walker)!
      this.#meetOrPart(walker, outing)
      const { key, trace } = outing.hangout
      if (trace && mark !== undefined) this.traces.set(key, { ...trace, stage: mark, age: 0 })
      if (!stay) return this.#onward(walker)
      walker.heading = stay.heading
      walker.rest = { pose: stay.pose, time: 0, seconds: stay.seconds, distance: stay.aim ?? 0, hitUp: stay.aimUp }
      if (stay.partner !== undefined) walker.rest.seconds = this.#untilOtherHits(stay)
      if (stay.pet) walker.pet?.route.push(...stay.pet)
      return
    }
    walker.length = 1
    if (outing) {
      const { door } = outing.hangout
      // Without the boat there, it strolls on.
      if (this.sailing !== undefined && isBoatTrip(outing.hangout)) walker.outing = undefined
      else if (door!.x === x && door!.z === z) return this.#onward(walker)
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
   * Picks something to do at a place nearby, where nobody else is going. So that they don't crowd its door, only a
   * few at a time are on their way to each place. Penguins walking a pet only go where pets are welcome.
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
    if (choices.length > 0) walker.outing = { hangout: pick(choices), step: -1 }
  }

  /**
   * How long a penguin stays in a rally: about as long as planned, but until the other one hits the ball, which nobody
   * misses then.
   */
  #untilOtherHits({ seconds, offset = 0 }: Stay): number {
    const since = (this.clock + seconds - offset - RALLY / 2) % RALLY
    return seconds + RALLY - ((since + RALLY) % RALLY)
  }

  /** Where the pet that lives by what it is doing joins it, unless it brought its own, and where that goes home. */
  #meetOrPart(walker: Walker, { hangout: { key, pet: resident }, step }: { hangout: Hangout; step: number }) {
    if (step === resident?.meet && !walker.pet) {
      walker.pet = this.residents.get(key)!
      walker.pet.route = [{ x: walker.fromX, y: walker.fromY, z: walker.fromZ }]
    } else if (step === resident?.part && walker.pet?.home) {
      walker.pet.route = [walker.pet.home]
      walker.pet = undefined
    }
  }

  /** Goes on to the next step of its outing, or back to strolling after the last. */
  #onward(walker: Walker) {
    const outing = walker.outing!
    const { steps, door } = outing.hangout
    let next = outing.step + 1
    if (next === steps.length) {
      if (door) {
        walker.outing = undefined
        walker.length = 1
        return
      }
      next = 0 // somewhere it can't walk away from, so it starts over
    }
    const step = steps[next]!
    // Only the door itself has to be free. Two who are done at once by the same door would else wait for each other.
    const isAtDoor = (other: Walker) => other !== walker && other.toX === door?.x && other.toZ === door.z
    if (next === steps.length - 1 && this.all.some(isAtDoor)) {
      walker.rest = { pose: "stand", time: 0, seconds: WAIT, distance: 0 }
      return
    }
    outing.step = next
    const dx = step.x - walker.fromX
    const dz = step.z - walker.fromZ
    const isLeaving = dx !== 0 || dz !== 0
    // Its pet comes the same way, round corners and over steps, though not when it is on its way into its lap.
    if (isLeaving && !step.lap) walker.pet?.route.push({ x: walker.fromX, y: walker.fromY, z: walker.fromZ })
    walker.toX = step.x
    walker.toZ = step.z
    walker.toY = step.y
    walker.toNormal = step.normal ?? UP
    walker.length = Math.max(0.01, Math.hypot(dx, step.y - walker.fromY, dz))
    if (isLeaving) walker.heading = Math.atan2(dx, dz)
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

  /** For a new penguin: always a free place that can't be walked to, else sometimes one of the others. */
  #startingOuting(): { hangout: Hangout; step: number } | undefined {
    const free = this.#freeHangouts()
    const stranded = free.filter((hangout) => !hangout.door)
    const choices = stranded.length > 0 ? stranded : Math.random() < START_OUT_CHANCE ? free : []
    if (choices.length === 0) return undefined
    const hangout = pick(choices)
    // Not out of sight, nor halfway through making something.
    const stays = hangout.steps.flatMap(({ stay, ball }, i) => (stay && !stay.hidden && ball === undefined ? [i] : []))
    return stays.length > 0 ? { hangout, step: pick(stays) } : undefined
  }

  /** A new penguin, already busy at one step of an outing. */
  #atStep(hangout: Hangout, index: number, speed: number): Walker {
    const { x, y, z, stay, lap } = hangout.steps[index]!
    const rest: Rest = {
      pose: stay!.pose,
      time: Math.random() * stay!.seconds,
      seconds: stay!.seconds,
      distance: stay!.aim ?? 0,
      hitUp: stay!.aimUp,
    }
    if (stay!.partner !== undefined) rest.seconds = rest.time + this.#untilOtherHits(stay!)
    const walker = { ...standingAt(x, y, z, stay!.heading, speed), rest, outing: { hangout, step: index } }
    // What it would have made there by then.
    const stage = hangout.steps.slice(0, index + 1).findLast(({ mark }) => mark !== undefined)?.mark
    if (hangout.trace && stage) this.traces.set(hangout.key, { ...hangout.trace, stage, age: 0 })
    const pet = this.residents.get(hangout.key)
    if (!pet) return walker
    // With its pet where that has got to by then.
    const place = lap
      ? inLap({ x, y, z }, stay!.heading)
      : (stay!.pet?.at(-1) ?? ahead({ x, y, z }, stay!.heading, PET_DISTANCE))
    Object.assign(pet, { x: place.x, y: place.y, z: place.z })
    return { ...walker, pet }
  }

  #freeHangouts(): Hangout[] {
    const taken = new Set(this.all.map(({ outing }) => outing?.hangout))
    return this.#hangouts.filter((hangout) => !taken.has(hangout) && !this.traces.has(hangout.key))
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

/** Straight up, for a penguin on level ground. */
const UP: Direction = { x: 0, y: 1, z: 0 }

/** Whether it is on its way from tile to tile. */
const isStrolling = ({ rest, outing }: Walker) => !rest && (outing?.step ?? -1) < 0

/** Whether two penguins walk toward each other or past each other, each from tile to tile. */
const isPassing = (walker: Walker, other: Walker) =>
  other !== walker && isStrolling(other) && Math.cos(other.heading - walker.heading) < -0.9

/** Whether two penguins are close enough to step aside for each other. */
const isNear = (a: Walker, b: Walker) => Math.abs(a.toX - b.fromX) + Math.abs(a.toZ - b.fromZ) < 1.6

/** So far in front of a penguin. */
const ahead = ({ x, y, z }: Point3, heading: number, distance: number): Point3 => ({
  x: x + Math.sin(heading) * distance,
  y,
  z: z + Math.cos(heading) * distance,
})

/** Where a pet sits in the lap of a penguin. */
function inLap(penguin: Point3, heading: number): Point3 {
  const { x, y, z } = ahead(penguin, heading, LAP.ahead)
  return { x, y: y + LAP.up, z }
}

const headingTo = (from: Point3, to: Point3) => Math.atan2(to.x - from.x, to.z - from.z)

/** A new penguin, before it moves. */
function standingAt(x: number, y: number, z: number, heading: number, speed: number): Walker {
  const at = { fromX: x, fromZ: z, fromY: y, toX: x, toZ: z, toY: y, fromNormal: UP, toNormal: UP }
  return { ...at, length: 1, progress: 0, walked: 0, heading, asideX: 0, asideZ: 0, speed }
}

/** The step of an outing that a penguin is on, if it is out at a place. */
export function currentStep({ outing }: Walker): Step | undefined {
  return outing && outing.hangout.steps[outing.step]
}

/** Places entered from the same tile share how far everything is from it. */
const doorKey = ({ door }: Hangout) => (door ? `${door.x},${door.z}` : "")

function pick<T>(list: readonly T[]): T {
  return list[Math.floor(Math.random() * list.length)]!
}
