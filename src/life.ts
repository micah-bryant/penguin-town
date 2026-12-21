import * as THREE from "three"
import type { Limb, Model } from "./render/assets"
import { leaning, PenguinLayer, type Place, standOn } from "./render/penguins"
import { addSnowball, createBoards, createSnowballs, PropLayer } from "./render/props"
import { LONGEST_STEP, type View } from "./render/scene"
import { createSnowfall } from "./render/snowfall"
import { catalogEntry } from "./sim/catalog"
import { GRID_SIZE, isLand } from "./sim/grid"
import { type Gear, hangoutsAt } from "./sim/outdoors"
import type { Pose } from "./sim/pose"
import type { Island } from "./sim/state"
import { currentStep, PLAY_DISTANCE, Walkers } from "./sim/walkers"

const MAX_PENGUINS = 90
/** How many penguins each building and outdoor place brings to the island. */
const PENGUINS_PER_SIGHT = 3
/** How much better than snow a path is to walk on. */
const PATH_APPEAL = 4
const PATH_HEIGHT = 0.055
/** How high pets hop, and how often per tile. */
const HOP_HEIGHT = 0.07
const HOPS_PER_TILE = 3
/** Pets played with at the Pet Park hop up and down in front of the penguin. Its height is set for each one. */
const playful = { ahead: PLAY_DISTANCE, up: 0, turn: Math.PI }
const HOPS_PER_SECOND = 2.2
/** Where gear goes, seen from the penguin. */
const UNDERNEATH = { ahead: 0, up: -0.02 }
const UNDERFOOT = { ahead: 0, up: 0 }
const UNDERFOOT_SURFING = { ahead: 0, up: 0, size: 2 }
/** How high a board lifts the penguin standing on it. */
const BOARD_HEIGHT = 0.035
/** Gear is only out while the penguin uses it: sitting on the tube, standing on the board, petting the pet. */
const USED_IN: Record<Gear, Pose> = { tube: "sit", skateboard: "board", surfboard: "board", pet: "pet" }

/**
 * Everything that only makes the island feel alive: strolling penguins and their pets, and falling snow.
 * Returns a function to call every frame. With reduced motion, penguins stand still and the rest is left out.
 */
export function bringToLife(island: Island, { scene }: View, penguin: Limb[], gear: { pet: Model; tube: Model }) {
  const isPath = (x: number, z: number) =>
    Number.isInteger(x) && Number.isInteger(z) && island.objectAt(x, z)?.type === "path"
  const appeal = (x: number, z: number) => {
    if (isPath(x, z)) return PATH_APPEAL
    return isLand(x, z) && !island.objectAt(x, z) ? 1 : 0
  }
  const walkers = new Walkers(GRID_SIZE, appeal)
  const penguins = new PenguinLayer(penguin, MAX_PENGUINS)
  penguins.group.position.set(0.5 - GRID_SIZE / 2, 0, 0.5 - GRID_SIZE / 2) // so penguins can be placed by tile number
  const snowballs = createSnowballs(MAX_PENGUINS)
  const pets = new PropLayer(gear.pet, MAX_PENGUINS)
  const tubes = new PropLayer(gear.tube, MAX_PENGUINS)
  const boards = createBoards(MAX_PENGUINS)
  const props = [snowballs, pets, tubes, boards]
  penguins.group.add(...props.map(({ mesh }) => mesh))
  scene.add(penguins.group)
  /** Seconds since the start, which keeps gliding penguins and playful pets moving. */
  let clock = 0
  /** Where a penguin and its pet are drawn, filled in again for each one rather than made anew every frame. */
  const where: Place = { x: 0, y: 0, z: 0, heading: 0 }
  const petWhere: Place = { x: 0, y: 0, z: 0, heading: 0 }
  /** The way the surface under a penguin faces, and how it leans to stand square on it, filled in the same way. */
  const normal = new THREE.Vector3()
  const tilt = new THREE.Quaternion()
  const trotting = { ahead: 0, up: 0 }

  const drawPenguins = (seconds: number) => {
    clock += seconds
    for (const layer of props) layer.clear()
    for (const [i, walker] of walkers.all.entries()) {
      const { fromX, fromY, fromZ, toX, toY, toZ, progress, walked, heading, rest } = walker
      const dx = toX - fromX
      const dz = toZ - fromZ
      const path = THREE.MathUtils.lerp(Number(isPath(fromX, fromZ)), Number(isPath(toX, toZ)), progress)
      where.x = fromX + dx * progress
      where.y = path * PATH_HEIGHT + THREE.MathUtils.lerp(fromY, toY, progress)
      where.z = fromZ + dz * progress
      where.heading = heading
      where.tilt = leaning(walker, normal, tilt)
      const step = currentStep(walker)
      const moving = dx !== 0 || dz !== 0 || fromY !== toY
      const pose = rest?.pose ?? (moving ? (step?.gait ?? "walk") : "stand")
      const time = rest?.time ?? (pose === "walk" ? walked : clock + i)
      const used = step?.gear && USED_IN[step.gear] === pose ? step.gear : undefined
      if (used) addGear(used, where, i)
      penguins.place(i, where, pose, time, seconds)
      if (rest?.pose === "throw") addSnowball(snowballs, where, rest.time, rest.distance)
      const hop = Math.abs(Math.sin(walked * Math.PI * HOPS_PER_TILE)) * HOP_HEIGHT
      // While a penguin plays with its own pet, that pet is drawn as the playing one, in front of it.
      if (walker.pet && used !== "pet") {
        Object.assign(petWhere, walker.pet).y = where.y
        trotting.up = moving ? hop : 0
        pets.add(petWhere, trotting)
      }
    }
    penguins.show(walkers.all.length)
    for (const layer of props) layer.show()
  }

  /** Adds what a penguin uses, and stands it on top when that is a board. */
  const addGear = (kind: Gear, place: Place, i: number) => {
    if (kind === "tube") return tubes.add(place, UNDERNEATH)
    if (kind === "pet") {
      playful.up = Math.abs(Math.sin((clock + i) * Math.PI * HOPS_PER_SECOND)) * HOP_HEIGHT
      return pets.add(place, playful)
    }
    boards.add(place, kind === "surfboard" ? UNDERFOOT_SURFING : UNDERFOOT)
    standOn(place, normal, BOARD_HEIGHT)
  }

  const onIslandChange = () => {
    const sights = [...island.objects].filter(({ type }) => catalogEntry(type).kind !== "decoration")
    const hangouts = hangoutsAt(island.objects, (x, z) => appeal(x, z) > 0)
    walkers.settle(Math.min(MAX_PENGUINS, sights.length * PENGUINS_PER_SIGHT), hangouts)
    drawPenguins(0)
  }
  island.onChange(onIslandChange)
  onIslandChange()

  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return () => {}

  const { snow, fall } = createSnowfall()
  scene.add(snow)
  return (seconds: number) => {
    const step = Math.min(seconds, LONGEST_STEP)
    walkers.advance(step)
    drawPenguins(step)
    fall(step)
  }
}
