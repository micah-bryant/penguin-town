import { expect, test, vi } from "vitest"
import { AT_CHRISTMAS, PLACED } from "../../src/sim/layout"
import { hangoutsAt } from "../../src/sim/outdoors"
import { distanceFrom, heightAt, isOpen, TOWN, wayTo } from "../../src/sim/town"

// The island as it is at Christmas, when more stands on it. It has to pass the tests of the town and its crowds too.

vi.mock("../../src/christmas", () => ({ CHRISTMAS: true }))
await import("./town.test")
await import("./crowds.test")

/** What penguins do at one of them. */
const posesAt = (type: string) =>
  hangoutsAt(
    TOWN.filter((thing) => thing.type === type),
    wayTo,
  ).flatMap(({ steps }) => steps.flatMap(({ stay }) => stay?.pose ?? []))

test("the giant snowman and the log cabin are there, with penguins at both", () => {
  expect(TOWN).toEqual(expect.arrayContaining([...AT_CHRISTMAS]))
  expect(posesAt("giantSnowman")).toEqual(expect.arrayContaining(["lift", "decorate", "throw", "dance"]))
  expect(posesAt("logCabin")).toEqual(expect.arrayContaining(["drink", "read", "toast", "decorate", "wave"]))
})

test("only what is right where they stand, or would hide them, makes way", () => {
  const gone = PLACED.filter((thing) => !TOWN.includes(thing))
  expect(gone.map(({ type }) => type).toSorted()).toEqual(["boulder", "tallPine"])
  for (const thing of AT_CHRISTMAS) {
    const { x, z } = thing
    expect(isOpen(Math.round(x), Math.round(z)), thing.type).toBe(false)
    expect(heightAt(x, z), `the ground under the ${thing.type}`).toBe(0) // not a bank
    // One sees it from the south, where the view starts.
    for (let south = z; south < z + 4; south += 0.25)
      for (const other of TOWN.filter(({ type }) => /pine/i.test(type)))
        expect(distanceFrom(other, [x, south]), `${other.type} before the ${thing.type}`).toBeGreaterThan(0)
  }
})
