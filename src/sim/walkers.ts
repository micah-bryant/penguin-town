import type { Direction, Hangout, Step } from "./outdoors"
import type { Pose } from "./pose"

/** A penguin strolling from tile to tile, or out at a place. Decoration only: nothing here changes the island. */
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
  /** What it stopped to do, if anything. */
  rest?: Rest | undefined
  /** Tiles per second, when walking. */
  readonly speed: number
  /** The pet it is taking for a walk, if any, which trots along behind. */
  readonly pet?: { x: number; z: number; heading: number } | undefined
  /** The outdoor place it is going to or is at, and which of its steps it is on: -1 while still on the way there. */
  outing?: { hangout: Hangout; step: number } | undefined
}

interface Rest {
  pose: Pose
  /** Seconds since it started, and how long it lasts. */
  time: number
  seconds: number
  /** How far away the penguin is that it throws a snowball at. */
  distance: number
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
/** How far in front of a penguin a pet plays, in tiles. */
export const PLAY_DISTANCE = 0.3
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
/** Seconds to wait when another penguin stands where it wants to go. */
const WAIT = 1

export class Walkers {
  all: Walker[] = []
  readonly #size: number
  readonly #appeal: Appeal
  #hangouts: readonly Hangout[] = []
  /** For each tile a place is entered from, how many steps every tile is from it. */
  #distances = new Map<string, Int32Array>()

  /** `size` is how many tiles the map has along each side. */
  constructor(size: number, appeal: Appeal) {
    this.#size = size
    this.#appeal = appeal
  }

  /**
   * Call when the island has changed: sets how many there should be and what there is to do outdoors, and moves any
   * that were built over. Those out at a place that is gone come back to the snow.
   */
  settle(count: number, hangouts: readonly Hangout[] = []) {
    this.#open(hangouts)
    const free = this.#freeTiles()
    // The others keep their place in the list, because it decides their color.
    for (let i = 0; i < count && free.length > 0; i++) {
      if (this.all[i] && !this.#isBuiltOver(this.all[i]!)) continue
      const speed = 0.6 + Math.random() * 0.5
      const heading = Math.random() * Math.PI * 2
      const start = this.#startingOuting()
      if (start) {
        this.all[i] = this.#atStep(start.hangout, start.step, speed)
        continue
      }
      const [[x, z]] = free.splice(Math.floor(Math.random() * free.length), 1) as [[number, number]]
      const rest: Rest = { pose: "stand", time: Math.random() * RESTS.stand, seconds: RESTS.stand, distance: 0 }
      const behind = { x: x - Math.sin(heading) * PET_DISTANCE, z: z - Math.cos(heading) * PET_DISTANCE, heading }
      const pet = Math.random() < PET_CHANCE ? behind : undefined
      this.all[i] = { ...standingAt(x, 0, z, heading, speed), rest, pet }
    }
    this.all = this.all.slice(0, count).filter((walker) => !this.#isBuiltOver(walker))
  }

  advance(seconds: number) {
    for (const walker of this.all) {
      if (walker.rest) {
        walker.rest.time += seconds
        if (walker.rest.time < walker.rest.seconds) continue
        walker.rest = undefined
        if (walker.outing && walker.outing.step >= 0) this.#onward(walker)
        continue
      }
      const step = currentStep(walker)
      const distance = (step?.speed ?? walker.speed) * seconds
      walker.progress += distance / walker.length
      walker.walked += distance
      if (walker.progress >= 1) this.#arrive(walker)
      this.#bringPet(walker)
    }
  }

  /** Pulls the pet along as if on a leash, so it cuts corners instead of turning on the spot. */
  #bringPet({ pet, fromX, fromZ, toX, toZ, progress }: Walker) {
    if (!pet) return
    const dx = fromX + (toX - fromX) * progress - pet.x
    const dz = fromZ + (toZ - fromZ) * progress - pet.z
    const distance = Math.hypot(dx, dz)
    if (distance <= PET_DISTANCE) return
    const share = 1 - PET_DISTANCE / distance
    pet.x += dx * share
    pet.z += dz * share
    pet.heading = Math.atan2(dx, dz)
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
      const stay = currentStep(walker)!.stay
      if (!stay) return this.#onward(walker)
      walker.heading = stay.heading
      walker.rest = { pose: stay.pose, time: 0, seconds: stay.seconds, distance: stay.aim ?? 0 }
      if (stay.pose === "pet" && walker.pet) {
        // Its own pet comes round in front to play, and is led on from there afterwards.
        walker.pet.x = x + Math.sin(stay.heading) * PLAY_DISTANCE
        walker.pet.z = z + Math.cos(stay.heading) * PLAY_DISTANCE
        walker.pet.heading = stay.heading + Math.PI
      }
      return
    }
    walker.length = 1
    if (outing) {
      const { door } = outing.hangout
      if (door!.x === x && door!.z === z) return this.#onward(walker)
      // Something was built in the way, so it gives up.
      if (this.#distances.get(doorKey(outing.hangout))![this.#index(x, z)]! < 0) walker.outing = undefined
    } else if (Math.random() < OUTING_CHANCE) this.#setOff(walker)
    else if (Math.random() < REST_CHANCE && !this.#distances.has(`${x},${z}`)) return this.#rest(walker) // not in a doorway
    const distances = walker.outing && this.#distances.get(doorKey(walker.outing.hangout))
    let best = 0
    for (const [dx, dz] of STEPS) {
      const appeal = this.#appeal(x + dx, z + dz)
      if (appeal === 0 || this.#isTaken(x + dx, z + dz)) continue
      const turn = dx * aheadX + dz * aheadZ // 1 is straight on, -1 is back
      let wish = Math.random() * appeal * (turn > 0 ? 3 : turn < 0 ? 0.2 : 1)
      // On the way somewhere, any step closer beats every other.
      if (distances && distances[this.#index(x + dx, z + dz)]! < distances[this.#index(x, z)]!) wish += 100
      if (wish <= best) continue
      best = wish
      walker.toX = x + dx
      walker.toZ = z + dz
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
    if (next === steps.length - 1 && door && this.#isTaken(door.x, door.z)) {
      walker.rest = { pose: "stand", time: 0, seconds: WAIT, distance: 0 }
      return
    }
    outing.step = next
    const dx = step.x - walker.fromX
    const dz = step.z - walker.fromZ
    walker.toX = step.x
    walker.toZ = step.z
    walker.toY = step.y
    walker.toNormal = step.normal ?? UP
    walker.length = Math.max(0.01, Math.hypot(dx, step.y - walker.fromY, dz))
    if (dx !== 0 || dz !== 0) walker.heading = Math.atan2(dx, dz)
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

  /** Learns what there is to do now, and finds again the outings that are still there. */
  #open(hangouts: readonly Hangout[]) {
    this.#hangouts = hangouts
    const byKey = new Map(hangouts.map((hangout) => [hangout.key, hangout]))
    this.#distances = new Map()
    for (const hangout of hangouts) {
      const key = doorKey(hangout)
      if (hangout.door && !this.#distances.has(key)) this.#distances.set(key, this.#distancesTo(hangout.door))
    }
    for (const walker of this.all) {
      if (!walker.outing) continue
      const found = byKey.get(walker.outing.hangout.key)
      if (found) walker.outing.hangout = found
      else if (walker.outing.step < 0) walker.outing = undefined // it was only on its way
    }
  }

  /** How many steps each tile is from a tile, or -1 where there is no way. */
  #distancesTo({ x, z }: { x: number; z: number }): Int32Array {
    const distances = new Int32Array(this.#size ** 2).fill(-1)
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
    const stays = hangout.steps.flatMap((step, i) => (step.stay ? [i] : []))
    return stays.length > 0 ? { hangout, step: pick(stays) } : undefined
  }

  /** A new penguin, already busy at one step of an outing. */
  #atStep(hangout: Hangout, index: number, speed: number): Walker {
    const { x, y, z, stay } = hangout.steps[index]!
    const rest: Rest = {
      pose: stay!.pose,
      time: Math.random() * stay!.seconds,
      seconds: stay!.seconds,
      distance: stay!.aim ?? 0,
    }
    return { ...standingAt(x, y, z, stay!.heading, speed), rest, outing: { hangout, step: index } }
  }

  #freeHangouts(): Hangout[] {
    const taken = new Set(this.all.map(({ outing }) => outing?.hangout))
    return this.#hangouts.filter((hangout) => !taken.has(hangout))
  }

  #isTaken(x: number, z: number): boolean {
    return this.all.some((other) => other.toX === x && other.toZ === z)
  }

  /** Out at a place, only when the place is gone; elsewhere, when the tile it is on can't be walked on. */
  #isBuiltOver(walker: Walker): boolean {
    if (walker.outing && walker.outing.step >= 0) return !this.#hangouts.includes(walker.outing.hangout)
    const { fromX, fromZ, toX, toZ } = walker
    return this.#appeal(fromX, fromZ) === 0 || this.#appeal(toX, toZ) === 0
  }

  #index(x: number, z: number): number {
    return z * this.#size + x
  }

  #freeTiles(): [x: number, z: number][] {
    const tiles = Array.from({ length: this.#size ** 2 }, (_, i): [number, number] => [
      i % this.#size,
      Math.floor(i / this.#size),
    ])
    return tiles.filter(([x, z]) => this.#appeal(x, z) > 0 && !this.#isTaken(x, z))
  }
}

/** Straight up, for a penguin on level ground. */
const UP: Direction = { x: 0, y: 1, z: 0 }

/** A new penguin, before it moves. */
function standingAt(x: number, y: number, z: number, heading: number, speed: number): Walker {
  const at = { fromX: x, fromZ: z, fromY: y, toX: x, toZ: z, toY: y, fromNormal: UP, toNormal: UP }
  return { ...at, length: 1, progress: 0, walked: 0, heading, speed }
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
