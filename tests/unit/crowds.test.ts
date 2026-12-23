import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { PENGUINS, REACH } from "../../src/life"
import { RIDE_SECONDS } from "../../src/sim/boat"
import { currentStep } from "../../src/sim/cast"
import { PLAY_SPOTS } from "../../src/sim/layout"
import { hangoutsAt } from "../../src/sim/outdoors"
import { heightAt, isOpen, TOWN, wayTo } from "../../src/sim/town"
import { Walkers } from "../../src/sim/walkers"
import { seedChance } from "./luck"

// How many penguins are where on the island as it is.

beforeEach(seedChance)
afterEach(() => void vi.restoreAllMocks())

const hangouts = hangoutsAt([...TOWN, ...PLAY_SPOTS], wayTo)
const crowds = new Map(hangouts.flatMap(({ place }) => (place ? [[place.name, place.headcount] as const] : [])))

/** The island with its penguins, as at the start of the game. */
function settled() {
  const walkers = new Walkers(REACH, (x, z) => Number(isOpen(x, z)), heightAt)
  walkers.settle(PENGUINS, hangouts, RIDE_SECONDS)
  /** How many are at each place that says how many it is to have. */
  const there = () => {
    const counts = new Map([...crowds.keys()].map((name) => [name, 0]))
    for (const { outing } of walkers.all) {
      const { place } = outing?.hangout ?? {}
      if (place && outing!.step >= 0) counts.set(place.name, counts.get(place.name)! + 1)
    }
    return counts
  }
  return { walkers, there }
}

test("from the start, penguins are at every place, and busy at much of what else there is to do", () => {
  const { walkers, there } = settled()
  expect(crowds.size).toBeGreaterThan(10)
  for (const [name, count] of there()) {
    const [least, most] = crowds.get(name)!
    // Nobody starts out in the middle of the half-pipe, so there are places for only two at the Skate Park.
    expect(count, name).toBeGreaterThanOrEqual(name === "skatePark:0" ? 2 : least)
    expect(count, name).toBeLessThanOrEqual(most)
  }
  const elsewhere = walkers.all.filter(({ outing }) => outing?.hangout.door && !outing.hangout.place)
  expect(elsewhere.length).toBeGreaterThan(10)
})

test("in time, no place on the island gets too many penguins, and none is left with too few for long", () => {
  const { walkers, there } = settled()
  const [few, steps] = [new Map<string, number>(), 6000]
  for (let i = 0; i < steps; i++) {
    walkers.advance(0.1)
    for (const [name, count] of there()) {
      const [least, most] = crowds.get(name)!
      if (count > most) throw new Error(`${count} at ${name}`)
      if (count < least) few.set(name, (few.get(name) ?? 0) + 1 / steps)
    }
  }
  expect([...few].filter(([, share]) => share > 0.4)).toEqual([])
})

test("what takes two is mostly done by two: snowball fights, volleyball and the boat", () => {
  const { walkers } = settled()
  const [fights, rallies] = [
    { alone: 0, both: 0 },
    { alone: 0, both: 0 },
  ]
  let [rides, wasOut] = [0, true]
  for (let i = 0; i < 9000; i++) {
    walkers.advance(0.1)
    const busy = walkers.all.filter(({ outing }) => outing && outing.step >= 0)
    const doing = (pose: string) =>
      busy.filter((walker) => walker.rest?.pose === pose && currentStep(walker)?.stay?.company)
    for (const walker of doing("throw")) {
      const [other] = currentStep(walker)!.stay!.company!
      const isThere = doing("throw").some(({ outing }) => outing!.hangout.key === other)
      fights[isThere ? "both" : "alone"]++
    }
    const players = doing("volley").length
    if (players > 0) rallies[players === 2 ? "both" : "alone"]++
    const isOut = walkers.sailing !== undefined
    if (isOut && !wasOut) rides++
    wasOut = isOut
  }
  expect(fights.both).toBeGreaterThan(5000)
  expect(fights.alone).toBeLessThan(fights.both / 50) // only while the other one is just turning away
  expect(rallies.both).toBeGreaterThan(rallies.alone)
  expect(rides).toBeGreaterThan(5) // in 15 minutes
})
