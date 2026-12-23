import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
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

/** How far those drawn are from a camera in the middle of the island. */
const awayFrom = (mesh: THREE.InstancedMesh) => drawn(mesh).map((at) => at.length())

test("penguins far from the camera are drawn simply and the others whole, and on a dense screen from farther", () => {
  const { penguins, farPenguins } = startLife(undefined, false, true)
  const [near, far] = [awayFrom(penguins), awayFrom(farPenguins)]
  expect(near.length).toBeGreaterThan(0)
  expect(far.length).toBeGreaterThan(0)
  expect(Math.max(...near)).toBeLessThan(Math.min(...far) + 0.5) // a pose can lift them a little
  expect(startLife(undefined, false, true, 1800).farPenguins.count).toBeLessThan(far.length / 2)
})

test("when nothing moves, penguins stay as they are, and as the view goes on, those then in it are drawn, whole from close by", () => {
  const camera = lookFromAbove(0)
  const { advance, penguins, farPenguins } = startLife(camera, true, true, 1800)
  const first = drawn(penguins).map((at) => at.toArray())
  expect(first.length).toBeGreaterThan(0)
  advance(3)
  expect(drawn(penguins).map((at) => at.toArray())).toEqual(first)
  lookFromAbove(10, camera)
  advance(3)
  expect(penguins.count).toBeGreaterThan(0)
  for (const at of drawn(penguins)) expect(Math.abs(at.x - 10)).toBeLessThan(7.1)
  expect(farPenguins.count).toBe(0)
  camera.position.y = 300 // far up, where the same are simple
  camera.far = 400
  camera.updateProjectionMatrix()
  camera.updateMatrixWorld()
  const count = penguins.count
  advance(3)
  expect([penguins.count, farPenguins.count]).toEqual([0, count])
})
