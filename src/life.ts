import * as THREE from "three"
import type { Limb, Model } from "./render/assets"
import { centerOf } from "./render/objects"
import { PenguinLayer } from "./render/penguins"
import { addSnowball, createSnowballs, PropLayer } from "./render/props"
import { LONGEST_STEP, type View } from "./render/scene"
import { createSnowfall } from "./render/snowfall"
import { catalogEntry } from "./sim/catalog"
import { effects } from "./sim/economy"
import { GRID_SIZE, isLand } from "./sim/grid"
import type { Island } from "./sim/state"
import { Walkers } from "./sim/walkers"
import { createCoinPops, type Earner } from "./ui/coinPops"

const MAX_PENGUINS = 60
/** How many penguins each building and outdoor place draws. */
const PENGUINS_PER_SIGHT = 3
/** How much better than snow a path is to walk on. */
const PATH_APPEAL = 4
const PATH_HEIGHT = 0.055
/** How high pets hop, and how often per tile. */
const HOP_HEIGHT = 0.07
const HOPS_PER_TILE = 3
/** Coin labels start about this high above the ground. */
const LABEL_HEIGHT = 2.2

/**
 * Everything that only makes the island feel alive: strolling penguins and their pets, snow and coin labels.
 * Returns a function to call every frame. With reduced motion, penguins stand still and the rest is left out.
 */
export function bringToLife(island: Island, { scene, camera }: View, penguin: Limb[], pet: Model) {
  const isPath = (x: number, z: number) => island.objectAt(x, z)?.type === "path"
  const walkers = new Walkers(GRID_SIZE, (x, z) => {
    if (isPath(x, z)) return PATH_APPEAL
    return isLand(x, z) && !island.objectAt(x, z) ? 1 : 0
  })
  const penguins = new PenguinLayer(penguin, MAX_PENGUINS)
  penguins.group.position.set(0.5 - GRID_SIZE / 2, 0, 0.5 - GRID_SIZE / 2) // so penguins can be placed by tile number
  const snowballs = createSnowballs(MAX_PENGUINS)
  const pets = new PropLayer(pet, MAX_PENGUINS)
  penguins.group.add(snowballs.mesh, pets.mesh)
  scene.add(penguins.group)

  const drawPenguins = (seconds: number) => {
    snowballs.clear()
    pets.clear()
    for (const [i, walker] of walkers.all.entries()) {
      const { fromX, fromZ, toX, toZ, progress, heading, rest } = walker
      const dx = toX - fromX
      const dz = toZ - fromZ
      const height = THREE.MathUtils.lerp(Number(isPath(fromX, fromZ)), Number(isPath(toX, toZ)), progress)
      const place = { x: fromX + dx * progress, y: height * PATH_HEIGHT, z: fromZ + dz * progress, heading }
      const walking = dx !== 0 || dz !== 0
      penguins.place(i, place, rest?.pose ?? (walking ? "walk" : "stand"), rest?.time ?? progress, seconds)
      if (rest?.pose === "throw") addSnowball(snowballs, place, rest.time, rest.distance)
      const hop = Math.abs(Math.sin(progress * Math.PI * HOPS_PER_TILE)) * HOP_HEIGHT
      if (walker.pet) pets.add({ ...walker.pet, y: place.y }, { ahead: 0, up: walking ? hop : 0 })
    }
    penguins.show(walkers.all.length)
    snowballs.show()
    pets.show()
  }

  let earners: Earner[] = []
  const onIslandChange = () => {
    const sights = [...island.objects].filter(({ type }) => catalogEntry(type).kind !== "decoration")
    walkers.settle(Math.min(MAX_PENGUINS, sights.length * PENGUINS_PER_SIGHT))
    drawPenguins(0)
    earners = sights
      .filter((object) => effects(object).income > 0)
      .map((object) => ({
        id: object.id,
        coinsPerSecond: (effects(object).income * island.summary.multiplier) / 60,
        onScreen() {
          const { x, y, z } = centerOf(object.type, object, new THREE.Vector3()).setY(LABEL_HEIGHT).project(camera)
          return z > 1 ? undefined : { left: `${(1 + x) * 50}%`, top: `${(1 - y) * 50}%` }
        },
      }))
  }
  island.onChange(onIslandChange)
  onIslandChange()

  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return () => {}

  const { snow, fall } = createSnowfall()
  scene.add(snow)
  const popCoins = createCoinPops()
  return (seconds: number) => {
    const step = Math.min(seconds, LONGEST_STEP)
    walkers.advance(step)
    drawPenguins(step)
    fall(step)
    popCoins(seconds, earners) // the full time, because the labels show coins that were really earned
  }
}
