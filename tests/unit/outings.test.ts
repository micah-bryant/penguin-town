import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { PENGUINS } from "../../src/life"
import { rideAt } from "../../src/sim/boat"
import { beyondSnow } from "../../src/sim/coast"
import { PLAY_SPOTS } from "../../src/sim/layout"
import { TOWN } from "../../src/sim/town"
import { seedChance } from "./luck"
import { drawn, startLife } from "./stage"

// What is drawn of the penguins' outings on the living island: the boat, and what they hold and leave behind.

vi.mock("../../src/render/snowfall", () => ({ createSnowfall: () => ({ snow: new THREE.Group(), fall: () => {} }) }))
beforeEach(seedChance)
afterEach(() => {
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

test("the Dock's boat goes out to sea, with penguins in it", () => {
  const { advance, penguins, gearMesh } = startLife()
  const boat = gearMesh("speedboat")
  const { x, y, z } = rideAt(TOWN.find(({ type }) => type === "dock")!).boat
  const isFarOut = () => drawn(boat)[0]!.distanceTo(new THREE.Vector3(x, y, z)) > 8
  for (let steps = 0; steps < 10_000 && !isFarOut(); steps++) advance(0.05)
  expect(isFarOut(), "it left the pier").toBe(true)
  const [at] = drawn(boat)
  const nearest = Math.min(...drawn(penguins).map((penguin) => penguin.distanceTo(at!)))
  expect(nearest, "from the boat to the nearest penguin").toBeLessThan(0.7)
})

const spots = (type: string) => [...TOWN, ...PLAY_SPOTS].filter((each) => each.type === type)

test("what penguins hold, throw and leave in the snow is drawn", () => {
  const { advance, bits } = startLife()
  /** Things to be seen, each at some time: where, how near to the middle of that, and what tells them from others. */
  const sights = [
    {
      name: "a line into the sea",
      type: "shoreFishing",
      near: 2,
      is: ({ x, z }: THREE.Vector3) => beyondSnow(x, z) > 0.4,
    },
    { name: "a finished snowman", type: "snowball", near: 0.6, is: ({ y }: THREE.Vector3) => y > 0.5 },
    { name: "a snow angel", type: "snowAngel", near: 0.5, is: ({ y }: THREE.Vector3) => y < 0.05 },
    { name: "a ball over the net", type: "volleyball", near: 0.8, is: ({ y }: THREE.Vector3) => y > 1 },
    { name: "a spade in the garden", type: "vegetableGarden", near: 1.2, is: ({ y }: THREE.Vector3) => y > 0.1 },
  ]
  const unseen = new Set(sights)
  for (let steps = 0; steps < 6000 && unseen.size > 0; steps++) {
    advance(0.1)
    if (steps % 5 > 0) continue
    const all = bits.flatMap(drawn)
    for (const sight of unseen)
      if (
        all.some(
          (bit) => sight.is(bit) && spots(sight.type).some(({ x, z }) => Math.hypot(x - bit.x, z - bit.z) < sight.near),
        )
      )
        unseen.delete(sight)
  }
  expect([...unseen].map(({ name }) => name)).toEqual([])
})

/** Sees from above what is up to 5 tiles from a point so far east of the middle. */
function lookFromAbove(east: number, camera = new THREE.OrthographicCamera(-5, 5, 5, -5, 0, 60)) {
  camera.position.set(east, 30, 0)
  camera.lookAt(east, 0, 0)
  camera.updateMatrixWorld()
  return camera
}

/** The penguins drawn while a camera is over the middle of the island, and then after it has gone east. */
const watch = (camera?: THREE.OrthographicCamera) => {
  seedChance()
  const { advance, penguins } = startLife(camera)
  return [0, 10].map((east) => {
    if (camera) lookFromAbove(east, camera)
    advance(0.1)
    return { east, places: drawn(penguins) }
  })
}

test("every penguin in view is drawn, also once the view has moved on, and few others are", () => {
  const everyone = watch()
  for (const [i, { east, places }] of watch(lookFromAbove(0)).entries()) {
    const awayBy = ({ x, z }: THREE.Vector3) => Math.max(Math.abs(x - east), Math.abs(z))
    const inView = everyone[i]!.places.filter((at) => awayBy(at) < 5.3)
    expect(inView.length).toBeGreaterThan(0)
    expect(places, `round ${east}`).toEqual(expect.arrayContaining(inView))
    for (const at of places) expect(awayBy(at)).toBeLessThan(7.1)
  }
})

test("when nothing moves all penguins are drawn, as that is only done once", () => {
  expect(startLife(lookFromAbove(0), true).penguins.count).toBe(PENGUINS)
})
