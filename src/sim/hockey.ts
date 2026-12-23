import { catalogEntry } from "./catalog"
import type { Thing } from "./layout"
import { islandPoints, type Point3 } from "./plan"
import type { Pose } from "./pose"
import { seenFrom } from "./shapes"
import type { Walker } from "./cast"

// The hockey match at the Ice Rink. It is played as it comes: whoever is there chases the puck, passes it and shoots, so
// that penguins can join in and leave whenever they like. Places are as seen from the middle of the rink, x to the right
// and z to the front, in tiles.

/** How large the rink is beside its model, blender/models/iceRink.py, whose measures those of the ice are. */
const SIZE = catalogEntry("iceRink").size

/** Which goal a player shoots at: 1 for the one on the right, -1 for the one on the left. */
export type Side = 1 | -1

/** Where the end of a stick is, seen from its player: how far ahead, and how far to the left. */
export const BLADE = { ahead: 0.32, side: -0.1 }
/** The line that the puck has to cross, half the width between the posts, and how deep it goes into the net. */
export const GOAL = { line: 2.15 * SIZE, half: 0.36 * SIZE, deep: 0.08 }

/** The parts of the ice, with round corners, that the puck and the players keep to. Neither goes behind a goal. */
const PUCK_ICE = { halfWidth: 2.5 * SIZE, halfDepth: 1.75 * SIZE, corner: 1.35 * SIZE, ends: 2.05 * SIZE }
const PLAYERS_ICE = { halfWidth: 2.4 * SIZE, halfDepth: 1.65 * SIZE, corner: 1.25 * SIZE, ends: GOAL.line - 0.35 }

/** Tiles a second. */
const SPEED = { chasing: 2, carrying: 1.8, guarding: 1.5, following: 1.5, shot: 5.2, pass: 3.2, inHand: 5 }
/** How fast players gain speed, and how fast they turn, in radians a second. */
const PUSH = 5
const TURN = 7
/** The longest that is worked out at once, in seconds. */
const TICK = 1 / 40
/** For how many seconds players cheer after a goal, and hold out their stick after a shot. */
const [CHEERING, SHOOTING] = [2.6, 0.45]
/** How near the puck has to come to a stick or to a body. */
const REACH = 0.17
const BODY = 0.2
/** How far players try to keep from each other, and how near they come at most. */
const [ROOM, WIDTH] = [0.75, 0.4]

interface Moving {
  x: number
  z: number
  vx: number
  vz: number
}

interface Player extends Moving {
  walker: Walker
  shoots: Side
  heading: number
  /** How many seconds it goes on playing. */
  left: number
  /** For how long it can't take the puck, having just lost it or played it. */
  fumbles: number
  /** For how long its stick is still out from a shot. */
  shooting: number
}

/** Turns points in tiles from the middle of the rink into points on the island. */
const fromRink = (rink: Thing) => islandPoints({ ...rink, size: 1 })

export class Match {
  readonly #rink: Thing | undefined
  /** In the order in which they came. */
  readonly #players = new Map<Walker, Player>()
  #puck: Moving = { x: 0, z: 0, vx: 0, vz: 0 }
  /** Who has the puck, for how long, and how far to the front or back it goes round the others with it. */
  #holder: Player | undefined
  #held = 0
  #lane = 0
  /** After a goal: for how long they still cheer, whose it was, and whether the puck is still to be brought back out. */
  #cheering = 0
  #scorers: Side = 1
  #isDeep = false

  /** Without a rink, players only stand about on the ice. */
  constructor(rink?: Thing) {
    this.#rink = rink
  }

  /** Where the puck is, while anyone plays. */
  get puck(): Point3 | undefined {
    const [first] = this.#players.keys()
    if (!first) return undefined
    return { ...fromRink(this.#rink!)([this.#puck.x, -this.#puck.z]), y: first.toY }
  }

  /** Moves everyone who plays. When a player is done, it goes on with its outing from where it is. */
  advance(seconds: number, walkers: readonly Walker[]) {
    if (!this.#rink) return
    for (const walker of walkers) if (!this.#players.has(walker)) this.#welcome(walker, this.#rink)
    for (let left = seconds; left > 1e-9 && this.#players.size > 0; left -= TICK) this.#play(Math.min(TICK, left))
    const toIsland = fromRink(this.#rink)
    const turn = (this.#rink.turn * Math.PI) / 180
    for (const { walker, x, z, heading } of this.#players.values()) {
      const at = toIsland([x, -z])
      walker.fromX = walker.toX = at.x
      walker.fromZ = walker.toZ = at.z
      walker.heading = heading + turn
    }
  }

  /** Lets a penguin play that has come to where it starts. The first one brings the puck. */
  #welcome(walker: Walker, rink: Thing) {
    const { rest, outing } = walker
    const shoots = rest && outing?.hangout.steps[outing.step]?.stay?.shoots
    if (!shoots) return
    const [x, z] = seenFrom(rink, [walker.toX, walker.toZ])
    const heading = walker.heading - (rink.turn * Math.PI) / 180
    const left = rest.seconds - rest.time
    rest.seconds = Infinity
    const player = { walker, shoots, x, z, vx: 0, vz: 0, heading, left, fumbles: 0, shooting: 0 }
    if (this.#players.size === 0) {
      const [bladeX, bladeZ] = bladeOf(player)
      this.#puck = { x: bladeX, z: bladeZ, vx: 0, vz: 0 }
      this.#cheering = 0
      this.#isDeep = false
      this.#take(player)
    }
    this.#players.set(walker, player)
  }

  #play(seconds: number) {
    const all = [...this.#players.values()]
    this.#cheering = Math.max(0, this.#cheering - seconds)
    this.#held += seconds
    for (const player of all) {
      player.left -= seconds
      player.fumbles = Math.max(0, player.fumbles - seconds)
      player.shooting = Math.max(0, player.shooting - seconds)
      this.#skate(player, all, seconds)
    }
    if (this.#holder) this.#carryPuck(this.#holder, all, seconds)
    else this.#slidePuck(all, seconds)
    for (const player of all) {
      show(player, this.#cheering > 0 && player.shoots === this.#scorers)
      this.#maybeLeave(player)
    }
  }

  /** Off the ice once its time is up. The last one there takes the puck along. */
  #maybeLeave(player: Player) {
    const isLast = this.#players.size === 1
    if (player.left > 0 || this.#cheering > 0 || (isLast && this.#holder !== player)) return
    if (this.#holder === player) this.#holder = undefined
    this.#players.delete(player.walker)
    player.walker.rest!.seconds = 0
  }

  /** Moves a player toward where it wants to be, clear of the others. */
  #skate(player: Player, all: readonly Player[], seconds: number) {
    const { x, z, speed } = this.#cheering > 0 ? { ...player, speed: 0 } : this.#wish(player, all)
    const far = Math.hypot(x - player.x, z - player.z)
    const share = far > 0 ? Math.min(speed, far * 3) / far : 0
    let [goX, goZ] = [(x - player.x) * share, (z - player.z) * share]
    // The others make room for whoever has the puck, or is about to get it.
    const goesFirst = this.#holder
      ? this.#holder === player
      : all.every((other) => distance(player, this.#puck) <= distance(other, this.#puck))
    for (const other of all) {
      const apart = Math.hypot(player.x - other.x, player.z - other.z)
      if (other === player || apart >= ROOM || apart === 0) continue
      const push = goesFirst ? 0 : ((ROOM - apart) * 8) / apart
      goX += (player.x - other.x) * push
      goZ += (player.z - other.z) * push
      const aside = Math.min(seconds, Math.max(0, WIDTH - apart)) / apart
      player.x += (player.x - other.x) * aside
      player.z += (player.z - other.z) * aside
    }
    const change = Math.hypot(goX - player.vx, goZ - player.vz)
    const gain = change > 0 ? Math.min(1, (PUSH * seconds) / change) : 0
    player.vx += (goX - player.vx) * gain
    player.vz += (goZ - player.vz) * gain
    player.x += player.vx * seconds
    player.z += player.vz * seconds
    keepOn(PLAYERS_ICE, player, 0)
    // It looks where it goes, or at the puck when it is near that or waits for it.
    const isWaiting = Math.hypot(player.vx, player.vz) < 0.4 || distance(player, this.#puck) < 0.6
    const looksAtPuck = this.#holder !== player && isWaiting
    const [lookX, lookZ] = looksAtPuck
      ? [this.#puck.x - player.x, this.#puck.z - player.z]
      : this.#holder === player && this.#isNearGoal(player)
        ? [player.shoots * GOAL.line - player.x, -player.z]
        : [player.vx, player.vz]
    if (Math.hypot(lookX, lookZ) < 0.05) return
    const gap = angleBetween(player.heading, Math.atan2(lookX, lookZ))
    player.heading += Math.sign(gap) * Math.min(Math.abs(gap), TURN * seconds)
  }

  /** Where a player wants to go, and how fast. */
  #wish(player: Player, all: readonly Player[]): { x: number; z: number; speed: number } {
    const [puck, holder, { shoots }] = [this.#puck, this.#holder, player]
    if (holder === player)
      return this.#isDeep
        ? { x: 0, z: player.z * 0.5, speed: SPEED.carrying }
        : { x: shoots * 1.5 * SIZE, z: this.#isNearGoal(player) ? player.z * 0.5 : this.#lane, speed: SPEED.carrying }
    const mates = all.filter((other) => other.shoots === shoots)
    // The one who has played longest keeps the goal, if there are two of them and anyone to keep it from.
    const keeper = mates.length > 1 && mates.length < all.length ? mates[0] : undefined
    if (keeper === player && Math.hypot(puck.x + shoots * GOAL.line, puck.z) > (holder ? 0 : 0.7 * SIZE))
      return { x: -shoots * PLAYERS_ICE.ends, z: clamp(puck.z * 0.45, GOAL.half * 0.8), speed: SPEED.guarding }
    const field = mates.filter((mate) => mate !== keeper || mate === player)
    const isNearest = field.every((mate) => distance(player, puck) <= distance(mate, puck))
    if (holder?.shoots !== shoots && isNearest) return { x: puck.x, z: puck.z, speed: SPEED.chasing }
    // Ahead of a mate that has the puck, on the other half of the ice; or else back between the puck and the own goal.
    if (holder?.shoots === shoots)
      return {
        x: clamp(holder.x + shoots * 0.8 * SIZE, 1.3 * SIZE),
        z: (holder.z > 0 ? -0.75 : 0.75) * SIZE,
        speed: SPEED.following,
      }
    return {
      x: clamp(puck.x - shoots * SIZE, 1.4 * SIZE),
      z: puck.z * 0.4 + (puck.z > 0 ? -0.4 : 0.4) * SIZE,
      speed: SPEED.following,
    }
  }

  #isNearGoal({ x, z, shoots }: Player) {
    return !this.#isDeep && Math.hypot(shoots * GOAL.line - x, z) < 1.3 * SIZE
  }

  /** The puck goes along at the end of a stick, until its player shoots or passes, or somebody else gets it. */
  #carryPuck(holder: Player, all: readonly Player[], seconds: number) {
    const puck = this.#puck
    const [x, z] = bladeOf(holder)
    const far = Math.hypot(x - puck.x, z - puck.z)
    const share = far > 0 ? Math.min(1, (SPEED.inHand * seconds) / far) : 0
    puck.x += (x - puck.x) * share
    puck.z += (z - puck.z) * share
    if (Math.abs(puck.x) < 0.5 * SIZE) this.#isDeep = false
    if (this.#isDeep || this.#cheering > 0) return
    const toGoal = Math.atan2(holder.shoots * GOAL.line - holder.x, -holder.z)
    const isFacingIt = Math.abs(angleBetween(holder.heading, toGoal)) < 0.4
    if (this.#held > 0.6 && this.#isNearGoal(holder) && isFacingIt) {
      const aim = { x: holder.shoots * (GOAL.line + GOAL.deep), z: (Math.random() * 2 - 1) * GOAL.half * 0.85 }
      return this.#hit(holder, aim, SPEED.shot)
    }
    const rival = all.find((other) => other.shoots !== holder.shoots && distance(other, puck) < 0.45)
    if (!rival || this.#held < 0.6) return
    const mate = all.find((other) => other !== holder && other.shoots === holder.shoots && isAhead(holder, other))
    if (mate) {
      const time = distance(mate, puck) / SPEED.pass
      return this.#hit(holder, { x: mate.x + mate.vx * time, z: mate.z + mate.vz * time }, SPEED.pass)
    }
    if (rival.fumbles > 0 || Math.random() > 1.5 * seconds) return
    holder.fumbles = 0.9
    this.#take(rival)
  }

  /** The puck slides on, off the boards and off whoever is in its way, until it is in a goal or somebody takes it. */
  #slidePuck(all: readonly Player[], seconds: number) {
    const puck = this.#puck
    const slowing = Math.exp(-0.5 * seconds)
    puck.vx *= slowing
    puck.vz *= slowing
    puck.x += puck.vx * seconds
    puck.z += puck.vz * seconds
    if (Math.abs(puck.x) > PUCK_ICE.ends && Math.abs(puck.z) < GOAL.half) {
      const deepest = GOAL.line + GOAL.deep
      if (Math.abs(puck.x) > GOAL.line && !this.#isDeep) {
        this.#isDeep = true
        this.#cheering = CHEERING
        this.#scorers = puck.x > 0 ? 1 : -1
      }
      if (Math.abs(puck.x) >= deepest) Object.assign(puck, { x: clamp(puck.x, deepest), vx: 0, vz: 0 })
    } else keepOn(PUCK_ICE, puck, 0.6)
    if (this.#cheering > 0) return
    const speed = Math.hypot(puck.vx, puck.vz)
    for (const player of all.filter(({ fumbles }) => fumbles === 0)) {
      const [x, z] = bladeOf(player)
      const isClose = distance(player, puck) < BODY
      if (speed < 3 && (isClose || Math.hypot(x - puck.x, z - puck.z) < REACH)) return this.#take(player)
      if (!isClose) continue
      // A shot bounces off.
      Object.assign(puck, { vx: -puck.vx * 0.3, vz: (Math.random() * 2 - 1) * 1.4 })
      player.fumbles = 0.2
    }
  }

  #take(player: Player) {
    this.#holder = player
    this.#held = 0
    this.#lane = (Math.random() * 2 - 1) * 1.1 * SIZE
  }

  #hit(player: Player, to: { x: number; z: number }, speed: number) {
    const puck = this.#puck
    const far = distance(to, puck) || 1
    puck.vx = ((to.x - puck.x) / far) * speed
    puck.vz = ((to.z - puck.z) / far) * speed
    player.fumbles = 0.6
    player.shooting = SHOOTING
    this.#holder = undefined
  }
}

/** Gives a player the pose for what it does. */
function show({ walker, shooting }: Player, isCheering: boolean) {
  const pose: Pose = isCheering ? "celebrate" : shooting > 0 ? "shoot" : "hockey"
  if (walker.rest!.pose !== pose) Object.assign(walker.rest!, { pose, time: 0 })
}

/** Where the end of a player's stick is. */
function bladeOf({ x, z, heading }: Pick<Player, "x" | "z" | "heading">): [x: number, z: number] {
  const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
  return [x + sin * BLADE.ahead + cos * BLADE.side, z + cos * BLADE.ahead - sin * BLADE.side]
}

/** Whether a player could pass to another: it is some way off, and not behind its back. */
function isAhead(from: Player, to: Player) {
  const way = Math.atan2(to.x - from.x, to.z - from.z)
  return distance(from, to) > 0.7 && Math.abs(angleBetween(from.heading, way)) < 1.4
}

/** Puts what has slid off its part of the ice back on the edge, where it bounces off with some of its speed. */
function keepOn({ halfWidth, halfDepth, corner, ends }: typeof PUCK_ICE, moving: Moving, bounce: number) {
  const { x, z } = moving
  const [middleX, middleZ] = [clamp(x, halfWidth - corner), clamp(z, halfDepth - corner)]
  const out = Math.hypot(x - middleX, z - middleZ)
  if (out > corner) {
    const [normalX, normalZ] = [(x - middleX) / out, (z - middleZ) / out]
    moving.x = middleX + normalX * corner
    moving.z = middleZ + normalZ * corner
    const speed = Math.max(0, moving.vx * normalX + moving.vz * normalZ) * (1 + bounce)
    moving.vx -= normalX * speed
    moving.vz -= normalZ * speed
  }
  if (Math.abs(moving.x) <= ends) return
  moving.x = clamp(moving.x, ends)
  if (moving.vx * moving.x > 0) moving.vx *= -bounce
}

const distance = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z)
const clamp = (value: number, most: number) => Math.min(most, Math.max(-most, value))
const angleBetween = (from: number, to: number) => Math.atan2(Math.sin(to - from), Math.cos(to - from))
