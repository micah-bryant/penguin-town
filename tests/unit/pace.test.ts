import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { PENGUINS, REACH } from "../../src/life"
import { loadRoom } from "../../src/render/assets"
import { currentStep, speedOf } from "../../src/sim/cast"
import { PLAY_SPOTS } from "../../src/sim/layout"
import { hangoutsAt } from "../../src/sim/outdoors"
import { type RoomName, ROOMS } from "../../src/sim/rooms"
import { heightAt, isOpen, TOWN, wayTo } from "../../src/sim/town"
import { Visitors } from "../../src/sim/visitors"
import { Walkers } from "../../src/sim/walkers"
import { loadFromDisk } from "./glb"
import { seedChance } from "./luck"

// Who strolls, walks and runs, in rooms and on the island.

beforeEach(() => {
  seedChance()
  loadFromDisk()
})
afterEach(() => void vi.restoreAllMocks())

test.each([
  ["bookRoom", 0.6, 0.8],
  ["nightClub", 0.7, 1.1],
  ["commandRoom", 1.7, 2.1],
] satisfies [RoomName, number, number][])(
  "in the %s, guests go from %s to %s tiles a second",
  async (name, least, most) => {
    const { plan } = await loadRoom(name)
    const visitors = new Visitors(plan, ROOMS[name]!)
    const speeds = new Set<number>()
    for (let t = 0; t < 120; t += 0.1) {
      visitors.advance(0.1)
      for (const walker of visitors.all)
        if (!walker.rest && currentStep(walker)?.speed === undefined) speeds.add(speedOf(walker))
    }
    expect(speeds.size).toBeGreaterThan(4) // each at a speed of its own
    expect(Math.min(...speeds)).toBeGreaterThanOrEqual(least)
    expect(Math.max(...speeds)).toBeLessThanOrEqual(most)
  },
)

test("in the Surf Shop, guests run to the lesson, and walk to all else", async () => {
  const { plan } = await loadRoom("surfShop")
  const visitors = new Visitors(plan, ROOMS.surfShop!)
  const paces = new Set<string>()
  for (let t = 0; t < 300; t += 0.1) {
    visitors.advance(0.1)
    for (const { rest, outing, pace } of visitors.all)
      if (!rest) paces.add(`${outing!.hangout.key.startsWith("surf ") ? "lesson" : "else"} ${pace}`)
  }
  expect(paces).toEqual(new Set(["lesson run", "else walk"]))
})

test("on the island, penguins run only to where there is something to run for, and never once they are there", () => {
  const walkers = new Walkers(REACH, (x, z) => Number(isOpen(x, z)), heightAt)
  walkers.settle(PENGUINS, hangoutsAt([...TOWN, ...PLAY_SPOTS], wayTo))
  const goals = new Set<string>()
  let after = 0
  for (let t = 0; t < 200; t += 0.1) {
    walkers.advance(0.1)
    for (const { pace, rest, outing } of walkers.all) {
      if (pace !== "run" || rest) continue
      expect(outing?.hangout.pace).toBe("run")
      goals.add(outing!.hangout.key.split(":")[0]!)
      if (outing!.hangout.steps.slice(0, Math.max(0, outing!.step)).some(({ stay }) => stay)) after++
    }
  }
  expect(goals.size).toBeGreaterThan(3)
  expect(after).toBe(0)
})
