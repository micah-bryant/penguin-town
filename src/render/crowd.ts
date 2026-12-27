import * as THREE from "three"
import { ahead as aheadOf, type Cast, currentStep, TRACE, type Walker } from "../sim/cast"
import { BALL } from "../sim/ball"
import type { Pet } from "../sim/pets"
import type { Gear, Stay, Step } from "../sim/plan"
import { HANDS_OVER } from "../sim/office"
import { FLIGHT, between, type Pose, REACH, RUMMAGE } from "../sim/pose"
import { PRINTS } from "../sim/press"
import type { Limb, Model } from "./assets"
import {
  addBall,
  addBalloon,
  addCoffeeTray,
  addAmber,
  addCooking,
  addCatch,
  addCups,
  addDiscs,
  addBrush,
  addDrumsticks,
  addHeld,
  addJackhammer,
  addJetpack,
  addNote,
  addNewspaper,
  addNewspapers,
  addParcels,
  addRolled,
  addSnowball,
  addSurfboard,
  addTray,
  addTrolley,
  addTrace,
  addTypedPage,
  addVolleyball,
  Bits,
  NEWS_IN_FLIPPERS,
  PAGE_IN_FLIPPERS,
} from "./held"
import { addCostume } from "./costumes"
import { leaning, PenguinLayer, type Place, standOn } from "./penguins"
import {
  ballAt,
  bowing,
  DEEPEST_BOW,
  maracasAt,
  marveling,
  type Offset,
  propelled,
  rocking,
  snowballAt,
  sprinting,
} from "./poses"
import { addTrick } from "./tricks"
import { addPizza, PetLayer, type PetModels, PropLayer, SLICES } from "./props"

/** How high pets hop. */
const HOP_HEIGHT = 0.07
/** Where gear goes, seen from the penguin. The tube is as big as those lying about on Sled Mountain. */
const TUBE = { ahead: 0, up: -0.02, size: 1.4 }
const UNDERFOOT = { ahead: 0, up: 0 }
/** From how high above the keeper's feet on it reaches up to a pet to brush it. */
const HIGH_UP = 0.1
const IN_FLIPPER = { ahead: 0.19, up: 0.17 }
/** How far whoever slides off a treadmill gets, from where on it goes down, and how much lower the floor is, as in blender/rooms/spa.py. */
const SLIDE = { back: 1.12, edge: 0.86, down: 0.17 }
/** A whole pizza reaches 0.15 around its middle, so it goes further out than a mug, or it is in the belly. */
const PIZZA_IN_FLIPPER = { ahead: 0.3, up: 0.17 }
/** What a penguin carries before it, in both flippers. */
const IN_BOTH_FLIPPERS = new Set<Gear>([
  "pizza",
  "tray",
  "coffee",
  "emptyTray",
  "parcels",
  "note",
  "papers",
  "newspaper",
  "page",
  "amber",
])
/** And in its left one. */
const IN_LEFT_FLIPPER = new Set<Gear>(["mug", "ball", "brush"])
const BALL_IN_FLIPPER = { ahead: 0.19, up: 0.17, side: 0.12 }
const NOTE_IN_FLIPPERS = { ahead: 0.27, up: 0.21 }
const AMBER_IN_FLIPPERS = { ahead: 0.25, up: 0.19 }
/** How much higher it is held up in delight. */
const HELD_UP = 0.32
const TRAY_IN_FLIPPERS = { ahead: 0.3, up: 0.19 }
/** Over the edge of the sofa of whoever it is brought to. */
const COFFEE_IN_FLIPPERS = { ahead: 0.29, up: 0.27 }
const AT_BELLY = { ahead: 0.22, up: 0.18 }
/** On edge under the left flipper, with its wheels to the body. */
const UNDER_ARM = { ahead: 0, up: 0.2, side: 0.17, tip: -Math.PI / 2 }
/** On the ground in front of the bench at the Skate Park, whose seat is that high there. */
const AT_ITS_FEET = { ahead: 0.36, up: -0.26, turn: Math.PI / 2 }
/** How high a skateboard and a surfboard lift the penguin standing on them. */
export const SKATEBOARD_HEIGHT = 0.055
const SURFBOARD_HEIGHT = 0.06

/** The models of what penguins have with them, and how many of each one penguin can need. */
const MOST_EACH = {
  tube: 1,
  liftChair: 1,
  skateboard: 1,
  pizzaSlice: SLICES,
  mug: 1,
  guitar: 1,
  tuba: 1,
  maraca: 2,
  receiver: 1,
}
type GearModel = keyof typeof MOST_EACH

interface CrowdSize {
  penguins: number
  pets: number
  /** Balls, sticks, cones and boxes, so many of each. */
  bits: number
}

/** How a crowd is seen. */
interface Sight {
  /** Whether something there is in the picture. All of them are when left out. */
  isInView?: (where: Place) => boolean
  /** Whether a penguin there is so far away that a simple one does. */
  isFar?: (where: Place) => boolean
  /** Moves a penguin whose seat goes somewhere. */
  carry?: (where: Place, part: NonNullable<Stay["aboard"]>) => void
}

/** 1 for a shape whose copies each have a color, and 0 for others. */
const hasColors = (each: THREE.Object3D) => Number((each as THREE.InstancedMesh).instanceColor !== null)

/** How large the snowball is that a penguin pushes, having been as large as the last step says before. */
const ballNow = ({ outing, progress, rest }: Walker, across: number) => {
  const before = outing!.hangout.steps[outing!.step - 1]?.ball ?? 0.08
  return rest ? across : before + (across - before) * progress
}

/**
 * Draws penguins with all that they hold, use, throw and leave behind, and their pets. Call `clear`, then `draw`, then
 * `show`. More can be added in between.
 */
export class CrowdLayer {
  readonly group: THREE.Group
  readonly bits: Bits
  readonly #penguins: PenguinLayer
  readonly #pets: PetLayer
  readonly #props = new Map<GearModel, PropLayer>()
  readonly #layers: { clear(): void; show(): void }[]
  /** Seconds since the start, which keeps gliding penguins moving. */
  #clock = 0
  /** Where a penguin is drawn, filled in again for each one rather than made anew every frame. */
  readonly #where: Place = { x: 0, y: 0, z: 0, heading: 0 }
  /** Where the body of one that wears something is drawn, filled in the same way. */
  readonly #body: Place = { x: 0, y: 0, z: 0, heading: 0, tilt: new THREE.Quaternion() }
  /** The same for everybody's head, for hats, glasses and receivers, by its number. */
  readonly heads: Place[] = []
  /** The way the surface under a penguin faces, and how it leans to stand square on it, filled in the same way. */
  readonly #normal = new THREE.Vector3()
  readonly #tilt = new THREE.Quaternion()
  /** How high a pet is over the place it is at, filled in the same way. */
  readonly #hopping = { ahead: 0, up: 0 }

  /** Takes the models of the pet and of all gear that is used there, and simpler limbs where penguins can be far away. */
  constructor(
    limbs: readonly Limb[],
    { pet, petGrumpy, petToothy, ...gear }: PetModels & Partial<Record<GearModel, Model>>,
    { penguins, pets, bits }: CrowdSize,
    farLimbs?: readonly Limb[],
  ) {
    this.#penguins = new PenguinLayer(limbs, penguins, Math.random, farLimbs)
    this.bits = new Bits(bits)
    this.#pets = new PetLayer({ pet, petGrumpy, petToothy }, pets)
    for (const [name, model] of Object.entries(gear) as [GearModel, Model][])
      this.#props.set(name, new PropLayer(model, penguins * MOST_EACH[name] + 1)) // and one that is nobody's
    this.#layers = [this.#penguins, this.bits, this.#pets, ...this.#props.values()]
    this.group = this.#penguins.group
    this.group.add(...this.bits.meshes, ...this.#pets.meshes, ...[...this.#props.values()].map(({ mesh }) => mesh))
    // Three.js works out how to draw a shape anew whenever those with colors for each copy and those without alternate.
    this.group.children.sort((a, b) => hasColors(b) - hasColors(a))
  }

  prop(name: GearModel): PropLayer {
    return this.#props.get(name)!
  }

  clear() {
    for (const layer of this.#layers) layer.clear()
  }

  show() {
    for (const layer of this.#layers) layer.show()
  }

  /** Forgets how everyone was standing, for when others come in their place. */
  forget() {
    this.#penguins.forget()
  }

  draw(cast: Cast, seconds: number, { isInView, isFar, carry }: Sight = {}) {
    this.#clock += seconds
    for (const pet of cast.residents.values()) this.#addPet(pet)
    for (const trace of cast.traces.values())
      addTrace(this.bits, trace, Math.min(1, (TRACE.lasts - trace.age) / TRACE.melts))
    const where = this.#where
    for (const [i, walker] of cast.all.entries()) {
      const { fromX, fromY, fromZ, toX, toY, toZ, walked, heading, rest, pet } = walker
      const step = currentStep(walker)
      const stay = rest && step?.stay
      cast.locate(walker, where)
      where.heading = heading
      where.tilt = leaning(walker, this.#normal, this.#tilt)
      where.toward =
        stay && stay.company && LOOKS_AT_COMPANY.has(rest!.pose) ? towardCompany(cast, walker, stay) : undefined
      const isMoving = toX !== fromX || toZ !== fromZ || fromY !== toY
      const pose = rest?.pose ?? (isMoving ? (step?.gait ?? "walk") : "stand")
      if (stay?.aboard) carry?.(where, stay.aboard)
      const beat = stay?.offset === undefined ? undefined : cast.clock - stay.offset
      const time = beat ?? rest?.time ?? (pose === "walk" || pose === "climb" ? walked : this.#clock + i)
      if (pose === "propel") where.y += propelled(time)
      if (pose === "sprint") {
        // Off the end of the belt, and down to the floor.
        const back = sprinting(time).slid * SLIDE.back
        where.x -= Math.sin(heading) * back
        where.z -= Math.cos(heading) * back
        where.y -= Math.min(1, Math.max(0, back - SLIDE.edge) * 5) * SLIDE.down
      }
      if (step?.gear && pose === "bow") {
        // What it plays goes down with it, and is still.
        where.tilt = this.#tilt.setFromAxisAngle(
          this.#normal.set(Math.cos(heading), 0, -Math.sin(heading)),
          bowing(time) * DEEPEST_BOW,
        )
        this.#gear[step.gear](pose, 0, step)
        where.tilt = undefined
      } else if (step?.gear && !stay?.hidden) this.#gear[step.gear](pose, rest ? time : 0, step)
      const isSeen = !stay?.hidden && (isInView?.(where) ?? true)
      const wears = walker.outing?.hangout.wears
      const held = heldAs(pose, step)
      const isSnowman = wears === "snowman" // which is never Santa
      this.#penguins.place(i, where, held, time, seconds, isSeen, isFar?.(where), isSnowman)
      const head = (this.heads[i] ??= { x: 0, y: 0, z: 0, heading: 0, tilt: new THREE.Quaternion() })
      if (isSeen) this.#penguins.bodyAt(head, true)
      if (pose !== "read" || step?.gear !== "newspaper")
        addHeld(this.bits, pose, time, where, stay?.color, cast.water, isSeen ? head : where)
      if (wears && isSeen && (isSnowman || !this.#penguins.isSanta(i))) {
        this.#penguins.bodyAt(this.#body)
        addCostume(this.bits, this.#body, head, wears)
      }
      if (stay?.discs) addDiscs(this.bits, where, stay.discs, stay.color!)
      if (step?.ball) addRolled(this.bits, pose, time, where, ballNow(walker, step.ball))
      if (pose === "throw" && step?.gear !== "ball")
        addSnowball(this.bits, where, snowballAt(time, rest!.distance, rest!.hitUp, rest!.lob))
      if (stay?.partner !== undefined)
        addVolleyball(this.bits, where, rest!.time, beat!, partnerOf(cast, walker, stay.partner))
      if (pet && !pet.home) this.#addPet(pet) // the others are drawn above, wherever they are
    }
  }

  #addPet(pet: Pet) {
    if (pet.playing !== undefined)
      return this.#pets.add(pet, addTrick(this.bits, pet, pet.color, pet.playing), pet.color)
    this.#hopping.up = Math.abs(Math.sin(pet.hops * Math.PI)) * HOP_HEIGHT
    if (pet.carries) addBall(this.bits, pet, { ahead: BALL.carried, up: this.#hopping.up + BALL.radius })
    this.#pets.add(pet, this.#hopping, pet.color)
  }

  /**
   * Adds what the penguin being drawn has with it, having been at it for `time` seconds, or 0 on the way there. A board
   * under its feet lifts it.
   */
  readonly #gear: Record<Gear, (pose: Pose, time: number, step: Step) => void> = {
    skateboard: (pose) => {
      if (pose === "walk") return this.#add("skateboard", UNDER_ARM)
      if (pose === "sit") return this.#add("skateboard", AT_ITS_FEET)
      this.#add("skateboard", UNDERFOOT)
      standOn(this.#where, this.#normal, SKATEBOARD_HEIGHT)
    },
    tube: (pose) => {
      if (pose === "sit") this.#add("tube", TUBE)
    },
    surfboard: (pose) => {
      if (pose !== "board") return
      addSurfboard(this.bits, this.#where)
      standOn(this.#where, this.#normal, SURFBOARD_HEIGHT)
    },
    // Whole in its flippers on the way, and then before whoever eats it on the table, where it gets less.
    pizza: (pose, time, { stay }) => {
      const slices = this.prop("pizzaSlice")
      if (pose === "walk") addPizza(slices, this.#where, PIZZA_IN_FLIPPER, 0)
      if (pose === "eat") addPizza(slices, this.#where, stay!.table!, time / stay!.seconds)
      const span = [0, stay?.takes ? REACH.ends * 0.8 : REACH.there] as const
      const at = (stay?.takes ?? stay?.puts) && this.#passed(PIZZA_IN_FLIPPER, time, stay, span, 0.2)
      if (at) addPizza(slices, at, { ahead: 0, up: 0 }, 0)
    },
    trolley: () => addTrolley(this.bits, this.#where, false),
    luggage: () => addTrolley(this.bits, this.#where, true),
    // The pose of drinking has a mug of its own, which goes up and down.
    mug: (pose) => {
      if (pose === "walk") this.#add("mug", IN_FLIPPER)
    },
    tray: (pose, _, { stay }) => {
      if (pose === "walk") addTray(this.bits, this.#where, TRAY_IN_FLIPPERS, true)
      if (pose === "munch") addTray(this.bits, this.#where, stay!.table!, false)
    },
    coffee: () => addCoffeeTray(this.bits, this.#where, COFFEE_IN_FLIPPERS, true, this.#clock),
    emptyTray: () => addCoffeeTray(this.bits, this.#where, COFFEE_IN_FLIPPERS, false, this.#clock),
    peel: (_, time, { stay }) => addCooking(this.bits, this.#where, time, stay!.pizzas!),
    cups: (_, time, { stay }) => addCups(this.bits, this.#where, time, stay!.cups!),
    parcels: (pose) => addParcels(this.bits, this.#where, pose === "sit" ? undefined : this.#clock),
    papers: (_, time, { stay }) => {
      const at = this.#passed(NEWS_IN_FLIPPERS, time, stay, reachSpan(stay))
      // The way round they lie in the bin and on the news desk, which face it.
      if (at) addNewspapers(this.bits.from(at), { ahead: 0, up: 0, turn: Math.PI }, PRINTS.stack)
    },
    newspaper: (pose, time, { stay }) => {
      const at = this.#passed(NEWS_IN_FLIPPERS, time, stay, [RUMMAGE.finds, RUMMAGE.out])
      if (pose === "read") addNewspaper(this.bits, this.#where, NEWS_IN_FLIPPERS, true)
      else if (at) addNewspaper(this.bits, at, { ahead: 0, up: 0 }, false)
    },
    page: (_, time, { stay }) => {
      const at = this.#passed(PAGE_IN_FLIPPERS, time, stay, reachSpan(stay))
      if (at) addTypedPage(this.bits, at)
    },
    balloon: () => addBalloon(this.bits, this.#where, this.#clock),
    // Its pet has it when it does anything else.
    ball: (pose, time, { stay }) => {
      if (pose === "throw") addBall(this.bits, this.#where, ballAt(time, stay!.aim!))
      if (pose === "walk" || pose === "stand") addBall(this.bits, this.#where, BALL_IN_FLIPPER)
    },
    brush: (pose, time, step) =>
      addBrush(this.bits, this.#where, pose === "pet" ? time : undefined, heldAs(pose, step) === "groom"),
    catch: (_, time, { stay }) => addCatch(this.bits, this.#where, time, stay!.color!),
    // From the desk where it was written into its flippers, or out of them onto another one, where it is one of many.
    note: (_, time, { stay }) => {
      const at = this.#passed(NOTE_IN_FLIPPERS, time, stay, [0, HANDS_OVER])
      if (at) addNote(this.bits, at)
    },
    amber: (pose, time, { stay }) => {
      const at = this.#passed(AMBER_IN_FLIPPERS, time, stay, [0, REACH.there])
      if (at) addAmber(this.bits, pose === "marvel" ? { ...at, y: at.y + marveling(time) * HELD_UP } : at)
    },
    jetpack: (_, time) =>
      addJetpack(this.bits, this.#where, true, time > FLIGHT.fires && time < FLIGHT.lands ? time : undefined),
    jackhammer: (pose, time) => {
      if (pose !== "walk") addJackhammer(this.bits, this.#where, time)
    },
    drumsticks: (_, time) => addDrumsticks(this.bits, this.#where, time),
    guitar: (_, time) => {
      const { turn, tip } = rocking(time)
      this.#add("guitar", {
        ahead: Math.cos(turn) * AT_BELLY.ahead,
        side: Math.sin(turn) * AT_BELLY.ahead,
        up: AT_BELLY.up,
        turn,
        tip: 0.35 + tip,
      })
    },
    tuba: (_, time) => this.#add("tuba", { ahead: 0, up: 0, turn: rocking(time).turn }),
    maracas: (_, time) => {
      for (const each of maracasAt(time)) this.#add("maraca", each)
    },
  }

  #add(name: GearModel, at: Offset) {
    this.prop(name).add(this.#where, at)
  }

  /** Where something is that somebody holds, or takes from somewhere or puts down there from one time to another, unless it hasn't got that
   * yet or any more. What is wide only goes down or up in the last share of the way before the body, clear of the edge. */
  #passed(
    held: Offset,
    time: number,
    stay: Stay | undefined,
    [from, to]: readonly [number, number],
    clears = 1,
  ): Place | undefined {
    const { y, heading } = this.#where
    const own = { ...aheadOf(this.#where, heading, held.ahead), y: y + held.up, heading }
    const other = stay?.takes ?? stay?.puts
    if (!other) return own
    if (stay!.takes ? time < from : time >= to) return undefined
    const share = between(time, from, to)
    const off = stay!.takes ? 1 - share : share
    const high = own.y + (other.y - own.y) * Math.min(1, off / clears) + 0.5 * off * (1 - off) // over the edge
    return { x: own.x + (other.x - own.x) * off, y: high, z: own.z + (other.z - own.z) * off, heading }
  }
}

/** From when to when something is on its way while somebody reaches out for it, or to put it down. */
const reachSpan = (stay: Stay | undefined): [number, number] =>
  stay?.takes ? [REACH.there, REACH.ends] : [0, REACH.there]

/** How a penguin holds itself in a pose with what it has with it at a step. */
function heldAs(pose: Pose, step: Step | undefined): Pose {
  if (!step?.gear) return pose
  if (step.gear === "brush" && pose === "pet") return step.stay!.pet![0]!.y - step.y > HIGH_UP ? "groom" : pose
  if (step.gear === "catch" && pose === "walk") return "lead"
  if (IN_LEFT_FLIPPER.has(step.gear)) return pose === "walk" ? "bring" : pose === "stand" ? "keep" : pose
  if (!IN_BOTH_FLIPPERS.has(step.gear)) return pose
  return pose === "walk" ? "carry" : pose === "stand" ? "hold" : pose
}

/** What two do who look at each other meanwhile. */
const LOOKS_AT_COMPANY = new Set<Pose>(["chat", "fit", "share", "dress", "duel", "talk"])

/** The direction to whoever somebody does something with, once that one is there. */
function towardCompany({ all }: Cast, { toX, toZ }: Walker, { company }: Stay) {
  for (const { outing, rest, toX: x, toZ: z } of all)
    if (rest && outing?.hangout.key === company![0]) return Math.atan2(x - toX, z - toZ)
  return undefined
}

/** The other one of a pair, if it is there too. */
function partnerOf({ all }: Cast, { toX, toZ }: Walker, key: string) {
  const other = all.find(({ outing, rest }) => outing?.hangout.key === key && rest?.pose === "volley")
  return other && { distance: Math.hypot(other.toX - toX, other.toZ - toZ), there: other.rest!.time }
}
