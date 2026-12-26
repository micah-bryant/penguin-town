import * as THREE from "three"
import type { Limb, Model } from "./render/assets"
import { BoatLayer } from "./render/boat"
import { CrowdLayer } from "./render/crowd"
import { addPuck } from "./render/held"
import type { Place } from "./render/penguins"
import { LONGEST_STEP, type View } from "./render/scene"
import { addLift } from "./render/lift"
import { createSnowfall } from "./render/snowfall"
import { RIDE_SECONDS } from "./sim/boat"
import { hangoutsAt } from "./sim/outdoors"
import { PLAY_SPOTS, TOUR_STOPS } from "./sim/layout"
import { liftOf } from "./sim/lift"
import type { Hangout } from "./sim/plan"
import { tourBy } from "./sim/tour"
import { heightAt, isOnWay, isOpen, TOWN, wayTo } from "./sim/town"
import { Walkers } from "./sim/walkers"

export const PENGUINS = 175
/**
 * From how many tiles away penguins are drawn simply, for each dot that the picture is high: from there they are about 25
 * dots high on every screen. That is 26 tiles in a picture 900 dots high, and about 48 on a phone with a dense screen.
 */
const FAR = 26 / 900
/** How far penguins stroll from the middle of the island: past every coast. */
export const REACH = 42
/** How much better than snow the ways and pavements are to walk on. */
const WAY_APPEAL = 4
const appeal = (x: number, z: number) => (isOpen(x, z) ? (isOnWay(x, z) ? WAY_APPEAL : 1) : 0)
/** More pets than can be about: one for each penguin, and the few that live at the Pet Park. */
const MOST_PETS = PENGUINS + 10
/** How far from the middle of Sled Mountain its lift goes, with its shadow. */
const LIFT_REACH = 14
/** Room for this many balls, sticks, cones and boxes each, more than are ever drawn at once. */
const MOST_BITS = 600
/** What penguins have with them that is a model of its own. */
export const GEAR_MODELS = ["pet", "petGrumpy", "petToothy", "tube", "liftChair", "skateboard", "speedboat"] as const
export type GearModels = Record<(typeof GEAR_MODELS)[number], Model>

/** The guided tour of the island, clear of what penguins do there. */
export function islandTour(hangouts: readonly Hangout[]) {
  const places = TOUR_STOPS.map(({ at, look }) => ({ at, sight: TOWN.find(({ type }) => type === look) }))
  const busy = hangouts.flatMap(({ steps }) => steps.filter(({ stay }) => stay))
  return tourBy(places, { isOpen, isOnWay, heightAt, busy, reach: REACH })
}

/**
 * Everything that only makes the island feel alive: strolling penguins and their pets, and falling snow.
 * Returns a function to call before each picture. With reduced motion, penguins stand still and the rest is left out.
 */
export function bringToLife(
  { scene, camera, renderer }: View,
  penguin: Limb[],
  gear: GearModels,
  farPenguin: Limb[] = [],
) {
  const walkers = new Walkers(REACH, appeal, heightAt)
  const { speedboat, ...held } = gear
  const crowd = new CrowdLayer(penguin, held, { penguins: PENGUINS, pets: MOST_PETS, bits: MOST_BITS }, farPenguin)
  const boat = new BoatLayer(
    speedboat,
    TOWN.find(({ type }) => type === "dock")!,
  )
  crowd.group.add(boat.mesh)
  const mountain = TOWN.find(({ type }) => type === "sledMountain")!
  scene.add(crowd.group)
  const isStill = matchMedia("(prefers-reduced-motion: reduce)").matches
  /** What the camera sees. */
  const sight = new THREE.Frustum()
  const seen = new THREE.Matrix4()
  const at = new THREE.Vector3()
  /** The space round the penguin being drawn, its shadow included. */
  const around = new THREE.Sphere()
  const isInView = ({ x, y, z }: Place) => {
    around.set(at.set(x, y, z), 1.5 + 1.3 * y) // the higher up, the farther off its shadow falls
    return sight.intersectsSphere(around)
  }
  const isFar = ({ x, y, z }: Place) =>
    farPenguin.length > 0 && camera.position.distanceTo(at.set(x, y, z)) > FAR * renderer.domElement.height
  const carry = boat.carry.bind(boat)

  const drawPenguins = (seconds: number) => {
    crowd.clear()
    sight.setFromProjectionMatrix(seen.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse))
    boat.draw(crowd.bits, crowd.prop("tube"), walkers.sailing)
    if (sight.intersectsSphere(around.set(at.set(mountain.x, 3, mountain.z), LIFT_REACH)))
      addLift(crowd.bits, crowd.prop("tube"), crowd.prop("liftChair"), liftOf(mountain), walkers.clock)
    if (walkers.puck) addPuck(crowd.bits, walkers.puck)
    crowd.draw(walkers, seconds, { isInView, isFar, carry })
    crowd.show()
  }

  const rink = TOWN.find(({ type }) => type === "iceRink")
  const hangouts = hangoutsAt([...TOWN, ...PLAY_SPOTS], wayTo)
  walkers.settle(PENGUINS, hangouts, RIDE_SECONDS, rink, islandTour(hangouts))
  drawPenguins(0)
  // Nobody moves then, but the view does, and with it who is in it and who is far away.
  if (isStill) return () => drawPenguins(0)

  const { snow, fall } = createSnowfall()
  scene.add(snow)
  return (seconds: number) => {
    const step = Math.min(seconds, LONGEST_STEP)
    walkers.advance(step)
    drawPenguins(step)
    fall(step)
  }
}
