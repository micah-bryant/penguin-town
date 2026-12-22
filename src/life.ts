import * as THREE from "three"
import type { Limb, Model } from "./render/assets"
import { BoatLayer } from "./render/boat"
import { addHeld, addPuck, addRolled, addSnowball, addSurfboard, addTrace, addVolleyball, Bits } from "./render/held"
import { leaning, PenguinLayer, type Place, standOn } from "./render/penguins"
import { snowballAt } from "./render/poses"
import { PetLayer, PropLayer } from "./render/props"
import { LONGEST_STEP, type View } from "./render/scene"
import { createSnowfall } from "./render/snowfall"
import { RIDE_SECONDS } from "./sim/boat"
import { type Gear, hangoutsAt } from "./sim/outdoors"
import type { Pet } from "./sim/pets"
import type { Pose } from "./sim/pose"
import { PLAY_SPOTS } from "./sim/layout"
import { heightAt, isOnWay, isOpen, TOWN, wayTo } from "./sim/town"
import { currentStep, TRACE, type Walker, Walkers } from "./sim/walkers"

const PENGUINS = 140
/** How far penguins stroll from the middle of the island: past every coast. */
const REACH = 28
/** How much better than snow the ways and pavements are to walk on. */
const WAY_APPEAL = 4
/** More pets than can be about: one for each penguin, and the few that live at the Pet Park. */
const MOST_PETS = PENGUINS + 10
/** Room for this many balls, sticks and boxes each, more than are ever drawn at once. */
const MOST_BITS = 600
/** How high pets hop. */
const HOP_HEIGHT = 0.07
/** Where gear goes, seen from the penguin. The tube is as big as those lying about on Sled Mountain. */
const TUBE = { ahead: 0, up: -0.02, size: 1.4 }
const CHAIR = { ahead: -0.04, up: 0 }
const UNDERFOOT = { ahead: 0, up: 0 }
/** On edge under the left flipper, with its wheels to the body. */
const UNDER_ARM = { ahead: 0, up: 0.2, side: 0.17, tip: -Math.PI / 2 }
/** On the ground in front of the bench at the Skate Park, whose seat is that high. */
const AT_ITS_FEET = { ahead: 0.36, up: -0.24, turn: Math.PI / 2 }
/** How high a skateboard and a surfboard lift the penguin standing on them. */
export const SKATEBOARD_HEIGHT = 0.055
const SURFBOARD_HEIGHT = 0.06
/** What penguins have with them that is a model of its own. */
export const GEAR_MODELS = ["pet", "tube", "liftChair", "skateboard", "speedboat"] as const
export type GearModels = Record<(typeof GEAR_MODELS)[number], Model>

/** How large the snowball is that a penguin pushes, having been as large as the last step says before. */
const ballNow = ({ outing, progress, rest }: Walker, across: number) => {
  const before = outing!.hangout.steps[outing!.step - 1]?.ball ?? 0.08
  return rest ? across : before + (across - before) * progress
}

/**
 * Everything that only makes the island feel alive: strolling penguins and their pets, and falling snow.
 * Returns a function to call every frame. With reduced motion, penguins stand still and the rest is left out.
 */
export function bringToLife({ scene, camera }: View, penguin: Limb[], gear: GearModels) {
  const appeals = new Map<string, number>()
  /** Worked out once for each tile. */
  const appeal = (x: number, z: number) => {
    const tile = `${x},${z}`
    let known = appeals.get(tile)
    if (known === undefined) appeals.set(tile, (known = isOpen(x, z) ? (isOnWay(x, z) ? WAY_APPEAL : 1) : 0))
    return known
  }
  const walkers = new Walkers(REACH, appeal, heightAt)
  const penguins = new PenguinLayer(penguin, PENGUINS)
  const bits = new Bits(MOST_BITS)
  const pets = new PetLayer(gear.pet, MOST_PETS)
  const boat = new BoatLayer(
    gear.speedboat,
    TOWN.find(({ type }) => type === "dock")!,
  )
  const tubes = new PropLayer(gear.tube, PENGUINS + 1) // and the one behind the boat
  const chairs = new PropLayer(gear.liftChair, PENGUINS)
  const skateboards = new PropLayer(gear.skateboard, PENGUINS)
  const layers = [penguins, bits, pets, tubes, chairs, skateboards]
  penguins.group.add(...bits.meshes, ...pets.meshes, boat.mesh, tubes.mesh, chairs.mesh, skateboards.mesh)
  scene.add(penguins.group)
  const isStill = matchMedia("(prefers-reduced-motion: reduce)").matches
  /** What the camera sees. */
  const sight = new THREE.Frustum()
  const seen = new THREE.Matrix4()
  const at = new THREE.Vector3()
  /** The space round the penguin being drawn, its shadow included. */
  const around = new THREE.Sphere()
  /** Seconds since the start, which keeps gliding penguins moving. */
  let clock = 0
  /** Where a penguin is drawn, filled in again for each one rather than made anew every frame. */
  const where: Place = { x: 0, y: 0, z: 0, heading: 0 }
  /** The way the surface under a penguin faces, and how it leans to stand square on it, filled in the same way. */
  const normal = new THREE.Vector3()
  const tilt = new THREE.Quaternion()
  /** How high a pet is over the place it is at, filled in the same way. */
  const hopping = { ahead: 0, up: 0 }
  const addPet = (pet: Pet) => {
    hopping.up = Math.abs(Math.sin(pet.hops * Math.PI)) * HOP_HEIGHT
    pets.add(pet, hopping, pet.color)
  }

  const drawPenguins = (seconds: number) => {
    clock += seconds
    for (const layer of layers) layer.clear()
    if (!isStill)
      sight.setFromProjectionMatrix(seen.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse))
    boat.draw(bits, tubes, walkers.sailing)
    if (walkers.puck) addPuck(bits, walkers.puck)
    for (const pet of walkers.residents.values()) addPet(pet)
    for (const trace of walkers.traces.values())
      addTrace(bits, trace, Math.min(1, (TRACE.lasts - trace.age) / TRACE.melts))
    for (const [i, walker] of walkers.all.entries()) {
      const { fromX, fromY, fromZ, toX, toY, toZ, progress, walked, heading, rest, pet } = walker
      const dx = toX - fromX
      const dz = toZ - fromZ
      where.x = fromX + dx * progress + walker.asideX
      where.z = fromZ + dz * progress + walker.asideZ
      // Between two tiles, one step up or down after another; at a place, straight from one height to the next.
      const isOnSteps = fromY !== toY && !walker.outing
      where.y = isOnSteps ? heightAt(where.x, where.z) : THREE.MathUtils.lerp(fromY, toY, progress)
      where.heading = heading
      where.tilt = leaning(walker, normal, tilt)
      const step = currentStep(walker)
      const moving = dx !== 0 || dz !== 0 || fromY !== toY
      const pose = rest?.pose ?? (moving ? (step?.gait ?? "walk") : "stand")
      const stay = rest && step?.stay
      if (stay?.aboard) boat.carry(where, stay.aboard)
      const beat = stay?.offset === undefined ? undefined : walkers.clock - stay.offset
      const time = beat ?? rest?.time ?? (pose === "walk" ? walked : clock + i)
      if (step?.gear) addGear[step.gear](pose)
      around.set(at.set(where.x, where.y, where.z), 1.5 + 1.3 * where.y) // the higher up, the farther off its shadow falls
      // When nothing moves they are all drawn once, wherever the view goes after that.
      penguins.place(i, where, pose, time, seconds, isStill || sight.intersectsSphere(around))
      addHeld(bits, pose, time, where, stay?.color)
      if (step?.ball) addRolled(bits, pose, time, where, ballNow(walker, step.ball))
      if (pose === "throw") addSnowball(bits, where, snowballAt(rest!.time, rest!.distance, rest!.hitUp))
      if (stay?.partner !== undefined) addVolleyball(bits, where, rest!.time, beat!, partnerOf(walker, stay.partner))
      if (pet && !pet.home) addPet(pet) // the others are drawn above, wherever they are
    }
    for (const layer of layers) layer.show()
  }

  /** The other one of a pair, if it is there too. */
  const partnerOf = ({ toX, toZ }: Walker, key: string) => {
    const other = walkers.all.find(({ outing, rest }) => outing?.hangout.key === key && rest?.pose === "volley")
    return other && { distance: Math.hypot(other.toX - toX, other.toZ - toZ), there: other.rest!.time }
  }

  /**
   * Adds what the penguin being drawn has with it while it uses that, and stands it on top of a board under its feet. It
   * also carries its skateboard when it isn't on it.
   */
  const addGear: Record<Gear, (pose: Pose) => void> = {
    skateboard(pose) {
      if (pose === "walk") return skateboards.add(where, UNDER_ARM)
      if (pose === "sit") return skateboards.add(where, AT_ITS_FEET)
      skateboards.add(where, UNDERFOOT)
      standOn(where, normal, SKATEBOARD_HEIGHT)
    },
    tube(pose) {
      if (pose === "sit") tubes.add(where, TUBE)
    },
    chair(pose) {
      if (pose === "sit") chairs.add(where, CHAIR)
    },
    surfboard(pose) {
      if (pose !== "board") return
      addSurfboard(bits, where)
      standOn(where, normal, SURFBOARD_HEIGHT)
    },
  }

  const rink = TOWN.find(({ type }) => type === "iceRink")
  walkers.settle(PENGUINS, hangoutsAt([...TOWN, ...PLAY_SPOTS], wayTo), RIDE_SECONDS, rink)
  drawPenguins(0)

  if (isStill) return () => {}

  const { snow, fall } = createSnowfall()
  scene.add(snow)
  return (seconds: number) => {
    const step = Math.min(seconds, LONGEST_STEP)
    walkers.advance(step)
    drawPenguins(step)
    fall(step)
  }
}
