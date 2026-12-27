import { SEA_LEVEL } from "./coast"
import { meetingAt } from "./company"
import { hop, land, movePet, type Pet, petAt, PET_COLORS, playOn, turnPet, waitAtHome, TRICK_CHANCE } from "./pets"
import { type Pace, speedAt } from "./pace"
import type { Direction, Hangout, Point3, Stay, Step, Trace } from "./plan"
import { type Pose, RALLY } from "./pose"

/** A penguin on its way somewhere or busy, on the island or in a room. */
export interface Walker {
  /** Where it is leaving: a tile, or somewhere at an outdoor place or in a room, with the height there. */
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
  /** How it gets where it is going, and how brisk it always is at that, 0 to 1. */
  pace: Pace
  readonly brisk: number
  /** The pet with it, if any, which trots along behind: its own, or one that lives there. */
  pet?: Pet | undefined
  /** What it is out to do, and which step of that it is on: -1 while still on the way there. */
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
  /** How high that snowball flies for how far it goes, unless as high as over the walls of the Snow Forts. */
  lob?: number
}

/**
 * How much later the one of two leaves than the other, in seconds. In much less, the first may just be passing the place
 * of the second on a detour, and then they walk away as one.
 */
const PARTING = 2.6
/** How far behind a penguin its pet stays, in tiles. */
export const PET_DISTANCE = 0.36
/** How far around a pet others have to be for it to get out its toy. */
const PLAY_ROOM = 0.6
/** Where a pet sits in a penguin's lap: how far in front of its middle, and how high; and how fast it gets there. */
const LAP = { ahead: 0.2, up: 0.08, speed: 3 }
/** How long what a penguin leaves in the snow stays there, in seconds, and how long of that it takes to melt. */
export const TRACE = { lasts: 50, melts: 3 }

/** Something that several penguins do together, such as a ride in the boat or a match. */
export interface Together {
  /** Goes on for some seconds, before anyone moves. `clock` says how late it is then. */
  advance(seconds: number, all: readonly Walker[], clock: number): void
}

/**
 * Penguins that each do one thing after another, step by step, with their pets and what they leave behind. What they do
 * next is up to whoever extends this: `decide` is asked each time a penguin has nothing to do.
 */
export abstract class Cast {
  all: Walker[] = []
  /** The pets that live there. Outdoors, each has the key of the thing to do that it waits for. */
  readonly residents = new Map<string, Pet>()
  /** What has been left in the snow, by the key of what was done there. */
  readonly traces = new Map<string, Trace>()
  /** Seconds gone by, for what several penguins do in time with each other. */
  clock = 0
  /** How high the water is that they swim in. */
  readonly water: number = SEA_LEVEL
  protected together: Together[] = []
  /** The stays of those who have found company. */
  readonly #met = new WeakSet<Rest>()

  /**
   * Says where a penguin goes next that has just got to a tile, while it strolls or is on its way to something. The step it
   * came by led so far ahead along X and Z.
   */
  protected abstract decide(walker: Walker, aheadX: number, aheadZ: number): void
  /** Whether somebody stays at what it does a little longer than it had in mind. */
  protected goesOn(_walker: Walker): boolean {
    return false
  }
  /** A penguin is through with all steps of what it was out to do. */
  protected abstract finish(walker: Walker): void

  /** How they walk there when nothing hurries them. */
  protected get pace(): Pace {
    return "walk"
  }

  /** What there is to see to now and then. */
  protected everySecond() {}
  /** Sends somebody who is free to do this, so that whoever does the other half of it isn't alone. */
  protected abstract call(key: string): void

  advance(seconds: number) {
    if (Math.floor(this.clock) !== Math.floor(this.clock + seconds)) {
      this.everySecond()
      for (const { company, calls } of this.#lonely()) if (Math.random() < calls) this.call(company)
    }
    this.clock += seconds
    for (const each of this.together) each.advance(seconds, this.all, this.clock)
    this.#melt(seconds)
    const out = new Set(this.all.map(({ pet }) => pet))
    const called = new Set(this.all.map(({ outing }) => outing?.hangout.pet?.key))
    for (const [key, pet] of this.residents) {
      if (out.has(pet)) continue
      waitAtHome(pet, seconds)
      if (pet.home!.roams && !called.has(key) && Math.random() < TRICK_CHANCE * seconds && this.#hasRoomToPlay(pet))
        pet.playing = 0
    }
    for (const walker of this.all) {
      this.#advance(walker, seconds)
      if (walker.pet) this.#bringPet(walker, walker.pet, seconds)
    }
    this.meet()
  }

  /** What is needed for those who can't or shouldn't do something alone, by its key, and how eagerly they call for that. */
  #lonely(): { company: string; calls: number }[] {
    const taken = new Set(this.all.map(({ outing }) => outing?.hangout.key))
    return this.all.flatMap((walker) => {
      const stay = nextTogether(walker)
      const hasMet = walker.rest !== undefined && this.#met.has(walker.rest)
      if (!stay || hasMet) return []
      const missing = stay.company!.filter((key) => !taken.has(key))
      return missing.map((company) => ({ company, calls: meetingAt(stay)!.calls }))
    })
  }

  /** What somebody is needed for right now, by its key. */
  protected wanted(): Set<string> {
    return new Set(this.#lonely().map(({ company }) => company))
  }

  /**
   * Two who came to do something together do it for as long as it takes from when the second one is there, and leave right
   * after each other. One is a turn ahead of the other, and neither has a clock below zero, which not every pose can take.
   */
  protected meet() {
    for (const walker of this.all) {
      const { rest } = walker
      const stay = rest && currentStep(walker)?.stay
      const both = meetingAt(stay)?.both
      if (!rest || !stay || !both) continue
      const other = this.all.find(({ outing }) => outing?.hangout.key === stay.company![0])
      const theirs = other?.rest && currentStep(other)?.stay
      const isThere = theirs?.company?.[0] === walker.outing!.hangout.key
      rest.pose = isThere ? stay.pose : both.alone
      if (this.#met.has(rest)) continue
      if (!isThere) {
        const isComing = other !== undefined && nextTogether(other) !== undefined
        rest.seconds = isComing ? both.waits.coming : both.waits.nobody
        continue
      }
      // Those who are at it from the start began a while ago, and go on to the end.
      const since = Math.min(rest.time, other!.rest!.time)
      stay.offset = this.clock - since
      theirs.offset = stay.offset - both.ahead
      for (const each of [rest, other!.rest!]) {
        each.seconds = each.time + both.seconds - (since % both.seconds) + (each === rest ? PARTING : 0)
        this.#met.add(each)
      }
    }
  }

  /** The pets of these things to do come to live there. */
  protected house(hangouts: readonly Hangout[]) {
    for (const { pet } of hangouts)
      if (pet) this.residents.set(pet.key, petAt(pet.home, this.residents.size % PET_COLORS, pet.home))
  }

  /**
   * Whether a pet has stopped somewhere with nobody near, and no other one plays, not with a guest's ball either: one at a
   * time is enough to watch.
   */
  #hasRoomToPlay(pet: Pet): boolean {
    const isNear = (x: number, z: number) => Math.hypot(x - pet.x, z - pet.z) < PLAY_ROOM
    return (
      pet.route.length === 0 &&
      ![...this.residents.values()].some(
        (other) => other.playing !== undefined || (other !== pet && isNear(other.x, other.z)),
      ) &&
      !this.all.some((walker) => isNear(walker.toX, walker.toZ) || currentStep(walker)?.gear === "ball")
    )
  }

  /** What was left in the snow goes in the end, once nobody is at it. */
  #melt(seconds: number) {
    if (this.traces.size === 0) return
    const busy = new Set(this.all.map(({ outing }) => outing && outing.step >= 0 && outing.hangout.key))
    for (const [key, trace] of this.traces) {
      if (busy.has(key)) continue
      trace.age += seconds
      if (trace.age > TRACE.lasts) this.traces.delete(key)
    }
  }

  #advance(walker: Walker, seconds: number) {
    if (walker.rest) {
      walker.rest.time += seconds
      if (walker.rest.time < walker.rest.seconds) return
      if (this.#wouldDropBall(walker) || this.goesOn(walker)) return void (walker.rest.seconds += RALLY)
      walker.rest = undefined
      if (walker.outing && walker.outing.step >= 0) this.onward(walker)
      return
    }
    if (this.waits(walker)) return
    const distance = speedOf(walker) * seconds
    walker.progress += distance / walker.length
    walker.walked += distance
    if (walker.progress >= 1) this.#arrive(walker)
  }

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
    if (!outing || outing.step < 0) return this.decide(walker, aheadX, aheadZ)
    const { stay, mark } = currentStep(walker)!
    this.#meetOrPart(walker, outing)
    const { key, trace } = outing.hangout
    if (trace && mark !== undefined) this.traces.set(key, { ...trace, stage: mark, age: 0 })
    if (!stay) return this.onward(walker)
    walker.heading = stay.heading
    walker.rest = { pose: stay.pose, time: 0, seconds: stay.seconds, distance: stay.aim ?? 0, hitUp: stay.aimUp }
    if (stay.partner !== undefined) walker.rest.seconds = this.#untilOtherHits(stay)
    if (stay.pet) walker.pet?.route.push(...stay.pet)
  }

  /** Fills in where a penguin is right now. */
  locate({ fromX, fromY, fromZ, toX, toY, toZ, progress, asideX, asideZ }: Walker, at: Point3) {
    at.x = fromX + (toX - fromX) * progress + asideX
    at.y = fromY + (toY - fromY) * progress
    at.z = fromZ + (toZ - fromZ) * progress + asideZ
  }

  /** Goes on to the next step of what it is out to do. */
  protected onward(walker: Walker) {
    const outing = walker.outing!
    const step = outing.hangout.steps[outing.step + 1]
    if (!step) return this.finish(walker)
    outing.step++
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
    if (isLeaving) walker.heading = Math.atan2(dx, dz) + (step.isBackward ? Math.PI : 0)
  }

  /**
   * Moves the pet: into the lap or along the way it has of its own at this step, or else after the penguin as if on a
   * leash. On open snow that cuts corners; at a place it goes the way the penguin went.
   */
  #bringPet(walker: Walker, pet: Pet, seconds: number) {
    if (playOn(pet, seconds)) return // it comes once it is done
    const { heading, rest } = walker
    const at = { x: 0, y: 0, z: 0 }
    this.locate(walker, at)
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

  /**
   * How long a penguin stays in a rally: about as long as planned, but until the other one hits the ball, which nobody
   * misses then.
   */
  #untilOtherHits({ seconds, offset = 0 }: Stay): number {
    const since = (this.clock + seconds - offset - RALLY / 2) % RALLY
    return seconds + RALLY - ((since + RALLY) % RALLY)
  }

  /** Whether the other one of a rally has only just come, so that the ball is still in the air over this one alone. */
  #wouldDropBall(walker: Walker): boolean {
    const partner = currentStep(walker)?.stay?.partner
    if (partner === undefined) return false
    const other = this.all.find(({ outing, rest }) => rest?.pose === "volley" && outing?.hangout.key === partner)
    return other !== undefined && other.rest!.time < RALLY / 2
  }

  /** Whether somebody who walks lets others go first right now. */
  protected waits(_walker: Walker): boolean {
    return false
  }

  /** The points by which a pet goes to somebody or home again, if not straight there. */
  protected petWay(_pet: Pet, _to: Point3): Point3[] {
    return []
  }

  /** Where the pet that lives by what it is doing joins it, unless it brought its own, and where that goes home. */
  #meetOrPart(walker: Walker, { hangout: { steps, pet: resident }, step }: { hangout: Hangout; step: number }) {
    if (step === resident?.meet && !walker.pet) {
      walker.pet = this.residents.get(resident.key)!
      const here = { x: walker.fromX, y: walker.fromY, z: walker.fromZ }
      // Up into a lap it goes from in front of that, and not through the penguin.
      const next = steps[step + 1]
      const beside = next?.lap && next.stay ? [ahead(here, next.stay.heading, PET_DISTANCE)] : []
      walker.pet.route = [...this.petWay(walker.pet, here), ...beside]
    } else if (step === resident?.part && walker.pet?.home) {
      walker.pet.route = [...this.petWay(walker.pet, walker.pet.home), walker.pet.home]
      walker.pet = undefined
    }
  }

  /** A new penguin, already busy at one step of an outing. */
  protected atStep(hangout: Hangout, index: number): Walker {
    const { x, y, z, stay, lap } = hangout.steps[index]!
    const rest: Rest = {
      pose: stay!.pose,
      time: stay!.seconds === Infinity ? 0 : Math.random() * stay!.seconds,
      seconds: stay!.seconds,
      distance: stay!.aim ?? 0,
      hitUp: stay!.aimUp,
    }
    if (stay!.partner !== undefined) rest.seconds = rest.time + this.#untilOtherHits(stay!)
    const walker = { ...standingAt(x, y, z, stay!.heading, this.pace), rest, outing: { hangout, step: index } }
    // What it would have made there by then.
    const stage = hangout.steps.slice(0, index + 1).findLast(({ mark }) => mark !== undefined)?.mark
    if (hangout.trace && stage) this.traces.set(hangout.key, { ...hangout.trace, stage, age: 0 })
    const pet = hangout.pet && this.residents.get(hangout.pet.key)
    if (!pet) return walker
    // With its pet where that has got to by then. One that lives right there is still in its basket, and as high as that.
    const share = Math.min(1, PET_DISTANCE / Math.max(0.01, Math.hypot(pet.x - x, pet.z - z)))
    const up = y + Math.max(0, pet.y - y) * share
    const place = lap
      ? inLap({ x, y, z }, stay!.heading)
      : (stay!.pet?.at(-1) ?? ahead({ x, y: up, z }, stay!.heading, PET_DISTANCE))
    Object.assign(pet, { x: place.x, y: place.y, z: place.z })
    return { ...walker, pet }
  }
}

/** Where on its way through what it is out to do a penguin needs somebody else, if that is still to come. */
const nextTogether = ({ outing }: Walker): Stay | undefined =>
  outing?.hangout.steps.slice(Math.max(0, outing.step)).find(({ stay }) => meetingAt(stay))?.stay

/** Straight up, for a penguin on level ground. */
const UP: Direction = { x: 0, y: 1, z: 0 }

/** So far in front of a penguin, or behind it if less than 0. */
export const ahead = ({ x, y, z }: Point3, heading: number, distance: number): Point3 => ({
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
export function standingAt(x: number, y: number, z: number, heading: number, pace: Pace): Walker {
  const at = { fromX: x, fromZ: z, fromY: y, toX: x, toZ: z, toY: y, fromNormal: UP, toNormal: UP }
  return { ...at, length: 1, progress: 0, walked: 0, heading, asideX: 0, asideZ: 0, pace, brisk: Math.random() }
}

/** The step of an outing that a penguin is on, if it is out at a place. */
export function currentStep({ outing }: Walker): Step | undefined {
  return outing && outing.hangout.steps[outing.step]
}

export function pick<T>(list: readonly T[]): T {
  return list[Math.floor(Math.random() * list.length)]!
}

/** How fast somebody goes when it isn't resting, in tiles a second. */
export const speedOf = (walker: Walker) => currentStep(walker)?.speed ?? speedAt(walker.pace, walker.brisk)

/** Moves a penguin toward so far to the right of the line it walks along, but by no more than `most`. */
export function keepRight(walker: Walker, far: number, most: number) {
  const [toX, toZ] = [-Math.cos(walker.heading) * far - walker.asideX, Math.sin(walker.heading) * far - walker.asideZ]
  const left = Math.hypot(toX, toZ)
  const share = left > 0 ? Math.min(1, most / left) : 0
  walker.asideX += toX * share
  walker.asideZ += toZ * share
}
