import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { type Hangout } from "../../src/sim/outdoors"
import { seedChance } from "./luck"
import { drawn, startLife } from "./stage"
import { atTheMiddle, doingAt, hangoutsByEveryWay, sizeOn } from "./walks"

// What penguins have with them out at a place: skateboards at the Skate Park, and the chairs of Sled Mountain's lift.

vi.mock("../../src/render/snowfall", () => ({ createSnowfall: () => ({ snow: new THREE.Group(), fall: () => {} }) }))
beforeEach(seedChance)
afterEach(() => {
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

const poses = ({ steps }: Hangout) => steps.map(({ gait, stay }) => stay?.pose ?? gait ?? "walk")

test("at the Skate Park, penguins have a skateboard with them from its edge until they are back there", () => {
  const visits = hangoutsByEveryWay(atTheMiddle("skatePark"))
  expect(visits.length).toBeGreaterThanOrEqual(5)
  for (const visit of visits) {
    // The first step is onto the park's edge, and the last from there back onto the snow.
    expect(visit.steps.slice(1, -1).map(({ gear }) => gear)).toEqual(visit.steps.slice(1, -1).map(() => "skateboard"))
    expect([visit.steps[0]!.gear, visit.steps.at(-1)!.gear]).toEqual([undefined, undefined])
    expect(poses(visit).includes("board")).toBe(true)
  }
})

/** Where a penguin leans on a slope, which is where it rides a ramp. */
const slopes = ({ steps }: Hangout) => steps.filter(({ normal }) => normal && normal.y < 0.9)

test("some ride the half-pipe, some drop into it from the deck, and some ride the small ramps in front", () => {
  const [visits, size] = [doingAt(atTheMiddle("skatePark")), sizeOn("skatePark")]
  const inPipe = visits.filter((visit) => slopes(visit).some(({ z }) => z < 0.45 * size))
  const inFront = visits.filter((visit) => slopes(visit).some(({ z }) => z > 0.87 * size))
  expect(inPipe).toHaveLength(3)
  expect(inPipe.filter(({ steps }) => steps.some(({ y, normal }) => normal && y > size))).toHaveLength(1)
  expect(inFront).toHaveLength(1)
  const [ramps] = inFront
  const along = slopes(ramps!).map(({ x }) => x)
  expect(Math.min(...along)).toBeLessThan(-2.3 * size) // up the quarter pipe
  expect(Math.max(...along)).toBeGreaterThan(-0.5 * size) // and down the far side of the hump
})

test("penguins ride up Sled Mountain in a chair", () => {
  for (const { steps } of hangoutsByEveryWay(atTheMiddle("sledMountain"))) {
    const up = steps.filter(({ gait, y }, i) => gait === "sit" && y > steps[i - 1]!.y)
    expect(up.length).toBeGreaterThan(3)
    for (const { gear } of up) expect(gear).toBe("chair")
    expect(steps.filter(({ gear }) => gear === "chair")).toHaveLength(up.length)
  }
})

test("chairs, skateboards, tubes and pets are drawn by the penguins that use them", () => {
  const { advance, penguins, gearMesh, pets } = startLife()
  expect(pets.count).toBeGreaterThanOrEqual(5) // those that live at the Pet Park, from the first picture on
  // How far each may be from the middle of a penguin's feet: a board leans against the bench's front at the most.
  const reach = { tube: 0.05, chair: 0.05, skateboard: 0.45 }
  const furthest = { tube: -1, chair: -1, skateboard: -1 }
  for (let frame = 0; frame < 400; frame++) {
    advance(0.1)
    const feet = drawn(penguins)
    for (const kind of ["tube", "chair", "skateboard"] as const)
      // The first tube is the one behind the boat.
      for (const each of drawn(gearMesh(kind === "chair" ? "liftChair" : kind)).slice(kind === "tube" ? 1 : 0))
        furthest[kind] = Math.max(furthest[kind], Math.min(...feet.map((penguin) => penguin.distanceTo(each))))
  }
  for (const kind of ["tube", "chair", "skateboard"] as const) {
    expect(furthest[kind], `some ${kind} was drawn`).toBeGreaterThanOrEqual(0)
    expect(furthest[kind], `from a ${kind} to the nearest penguin`).toBeLessThan(reach[kind])
  }
})
