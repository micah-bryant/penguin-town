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
