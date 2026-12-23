import * as THREE from "three"
import type { Limb, Model } from "./render/assets"
import { BoatLayer } from "./render/boat"
import { CrowdLayer } from "./render/crowd"
import { addPuck } from "./render/held"
import type { Place } from "./render/penguins"
import { LONGEST_STEP, type View } from "./render/scene"
import { createSnowfall } from "./render/snowfall"
import { RIDE_SECONDS } from "./sim/boat"
import { hangoutsAt } from "./sim/outdoors"
import { PLAY_SPOTS } from "./sim/layout"
import { heightAt, isOnWay, isOpen, TOWN, wayTo } from "./sim/town"
import { Walkers } from "./sim/walkers"

const PENGUINS = 140
/** How far penguins stroll from the middle of the island: past every coast. */
const REACH = 28
/** How much better than snow the ways and pavements are to walk on. */
const WAY_APPEAL = 4
/** More pets than can be about: one for each penguin, and the few that live at the Pet Park. */
const MOST_PETS = PENGUINS + 10
/** Room for this many balls, sticks and boxes each, more than are ever drawn at once. */
const MOST_BITS = 600
/** What penguins have with them that is a model of its own. */
export const GEAR_MODELS = ["pet", "petGrumpy", "petToothy", "tube", "liftChair", "skateboard", "speedboat"] as const
export type GearModels = Record<(typeof GEAR_MODELS)[number], Model>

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
  const { speedboat, ...held } = gear
  const crowd = new CrowdLayer(penguin, held, { penguins: PENGUINS, pets: MOST_PETS, bits: MOST_BITS })
  const boat = new BoatLayer(
    speedboat,
    TOWN.find(({ type }) => type === "dock")!,
  )
  crowd.group.add(boat.mesh)
  scene.add(crowd.group)
  const isStill = matchMedia("(prefers-reduced-motion: reduce)").matches
  /** What the camera sees. */
  const sight = new THREE.Frustum()
  const seen = new THREE.Matrix4()
  const at = new THREE.Vector3()
  /** The space round the penguin being drawn, its shadow included. */
  const around = new THREE.Sphere()
  /** When nothing moves they are all drawn once, wherever the view goes after that. */
  const isInView = ({ x, y, z }: Place) => {
    if (isStill) return true
    around.set(at.set(x, y, z), 1.5 + 1.3 * y) // the higher up, the farther off its shadow falls
    return sight.intersectsSphere(around)
  }
  const carry = boat.carry.bind(boat)

  const drawPenguins = (seconds: number) => {
    crowd.clear()
    if (!isStill)
      sight.setFromProjectionMatrix(seen.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse))
    boat.draw(crowd.bits, crowd.prop("tube"), walkers.sailing)
    if (walkers.puck) addPuck(crowd.bits, walkers.puck)
    crowd.draw(walkers, seconds, { isInView, carry })
    crowd.show()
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
