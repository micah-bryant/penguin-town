import * as THREE from "three"
import type { Part } from "./render/assets"
import { centerOf } from "./render/objects"
import { PenguinLayer } from "./render/penguins"
import type { View } from "./render/scene"
import { createSnowfall } from "./render/snowfall"
import { catalogEntry } from "./sim/catalog"
import { effects } from "./sim/economy"
import { GRID_SIZE, isLand } from "./sim/grid"
import type { Island } from "./sim/state"
import { Walkers } from "./sim/walkers"
import { createCoinPops, type Earner } from "./ui/coinPops"

const MAX_PENGUINS = 60
const PENGUINS_PER_BUILDING = 3
/** How much better than snow a path is to walk on. */
const PATH_APPEAL = 4
const PATH_HEIGHT = 0.055
const WADDLES_PER_TILE = 2.5
/** Coin labels start about this high above the ground. */
const LABEL_HEIGHT = 2.2
/** Longer frames, as after a hidden tab, count as this many seconds, so nothing leaps away. */
const LONGEST_STEP = 0.5

/**
 * Everything that only makes the island feel alive: strolling penguins, snow and coin labels.
 * Returns a function to call every frame. With reduced motion, penguins stand still and the rest is left out.
 */
export function bringToLife(island: Island, { scene, camera }: View, penguin: Part[]) {
  const isPath = (x: number, z: number) => island.objectAt(x, z)?.type === "path"
  const walkers = new Walkers(GRID_SIZE, (x, z) => {
    if (isPath(x, z)) return PATH_APPEAL
    return isLand(x, z) && !island.objectAt(x, z) ? 1 : 0
  })
  const penguins = new PenguinLayer(penguin, MAX_PENGUINS)
  penguins.group.position.set(0.5 - GRID_SIZE / 2, 0, 0.5 - GRID_SIZE / 2) // so penguins can be placed by tile number
  scene.add(penguins.group)

  const drawPenguins = (seconds: number) => {
    for (const [i, { fromX, fromZ, toX, toZ, progress }] of walkers.all.entries()) {
      const dx = toX - fromX
      const dz = toZ - fromZ
      const walking = dx !== 0 || dz !== 0
      if (walking) penguins.turn(i, Math.atan2(dx, dz), seconds)
      const height = THREE.MathUtils.lerp(Number(isPath(fromX, fromZ)), Number(isPath(toX, toZ)), progress)
      const waddle = walking ? Math.sin(progress * Math.PI * 2 * WADDLES_PER_TILE) : 0
      penguins.place(i, fromX + dx * progress, height * PATH_HEIGHT, fromZ + dz * progress, waddle)
    }
    penguins.show(walkers.all.length)
  }

  let earners: Earner[] = []
  const onIslandChange = () => {
    const buildings = [...island.objects].filter(({ type }) => catalogEntry(type).kind === "building")
    walkers.settle(Math.min(MAX_PENGUINS, buildings.length * PENGUINS_PER_BUILDING))
    drawPenguins(0)
    earners = buildings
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
