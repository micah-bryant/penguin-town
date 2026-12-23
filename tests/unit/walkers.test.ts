import { beforeEach, expect, test, vi } from "vitest"
import { PET_DISTANCE, type Walker } from "../../src/sim/cast"
import { petAt } from "../../src/sim/pets"
import type { Headcount, Hangout } from "../../src/sim/plan"
import { Walkers } from "../../src/sim/walkers"
import { seedChance } from "./luck"

beforeEach(seedChance)

const SIZE = 6

/** Open snow, apart from the given tiles. */
function field(...blocked: string[]) {
  const walls = new Set(blocked)
  const appeal = (x: number, z: number) => (x < 0 || z < 0 || x >= SIZE || z >= SIZE || walls.has(`${x},${z}`) ? 0 : 1)
  return { walls, walkers: new Walkers(SIZE, appeal) }
}

test("penguins keep to free tiles, one step at a time, and only share one while they pass each other", () => {
  const { walls, walkers } = field("2,2", "2,3", "4,1")
  walkers.settle(12)
  expect(walkers.all).toHaveLength(12)
  let steps = 0
  const shared: number[] = []
  for (let i = 0; i < 2000; i++) {
    walkers.advance(0.1)
    for (const [k, one] of walkers.all.entries())
      for (const other of walkers.all.slice(k + 1).filter(({ toX, toZ }) => toX === one.toX && toZ === one.toZ))
        shared.push(Math.cos(one.heading - other.heading))
    for (const { fromX, fromZ, toX, toZ, progress } of walkers.all) {
      const distance = Math.abs(toX - fromX) + Math.abs(toZ - fromZ)
      expect(distance).toBeLessThanOrEqual(1)
      expect(walls.has(`${toX},${toZ}`)).toBe(false)
      expect(progress).toBeLessThan(1)
      steps += distance
    }
  }
  expect(steps).toBeGreaterThan(0)
  expect(shared.length).toBeGreaterThan(0)
  // They come from opposite sides.
  for (const cosine of shared) expect(cosine).toBeLessThan(-0.9)
})

/** Where a penguin walking along the X axis is. */
const place = ({ fromX, toX, progress, asideX, asideZ }: Walker) => ({
  x: fromX + (toX - fromX) * progress + asideX,
  z: asideZ,
})

test("two penguins in a lane as wide as one get past each other, each keeping to its right", () => {
  const LONG = 9
  const lane = new Walkers(LONG, (x, z) => (z === 0 && x >= 0 && x < LONG ? 1 : 0))
  vi.spyOn(Math, "random").mockReturnValue(0.9) // no pet, and straight on
  lane.settle(2)
  const [east, west] = lane.all as [Walker, Walker]
  const start = { fromZ: 0, toZ: 0, progress: 0, rest: undefined }
  Object.assign(east, start, { fromX: 1, toX: 2, heading: Math.PI / 2 })
  Object.assign(west, start, { fromX: 7, toX: 6, heading: -Math.PI / 2 })
  let nearest = Infinity
  for (let i = 0; i < 200 && place(east).x < place(west).x + 1; i++) {
    lane.advance(0.05)
    const [a, b] = [place(east), place(west)]
    if (Math.abs(a.x - b.x) < 0.1) nearest = Math.min(nearest, a.z - b.z)
  }
  seedChance()
  expect(place(east).x).toBeGreaterThan(place(west).x)
  expect(nearest).toBeGreaterThan(0.28) // the one going east on the south side, its right
  expect(nearest).toBeLessThan(0.4)
})

test("penguins stop to do things, and snowballs are thrown at a penguin in reach", () => {
  const { walkers } = field()
  walkers.settle(8)
  const seen = new Set<string>()
  for (let i = 0; i < 5000; i++) {
    const before = walkers.all.map(({ toX, toZ }) => ({ toX, toZ }))
    walkers.advance(0.1)
    for (const { rest, heading, toX, toZ, fromX, fromZ } of walkers.all) {
      if (!rest) continue
      expect([toX, toZ]).toEqual([fromX, fromZ])
      if (rest.pose !== "throw" || seen.has("throw") || rest.time > 0) continue
      const aim = [toX + Math.sin(heading) * rest.distance, toZ + Math.cos(heading) * rest.distance]
      // The other one may have moved on in this very step, before or after the throw was decided.
      const hit = [...before, ...walkers.all].some(
        (other) => Math.hypot(other.toX - aim[0]!, other.toZ - aim[1]!) < 0.01,
      )
      expect(hit).toBe(true)
      seen.add("throw")
    }
    for (const { rest } of walkers.all) if (rest && rest.pose !== "throw") seen.add(rest.pose)
  }
  expect([...seen].toSorted()).toEqual(["dance", "sit", "stand", "throw", "wave"])
})

test("as many penguins come as there is room for", () => {
  const everywhere = Array.from({ length: SIZE * SIZE }, (_, i) => `${i % SIZE},${Math.floor(i / SIZE)}`)
  for (const room of [2, 0]) {
    const { walkers } = field(...everywhere.slice(room))
    walkers.settle(8)
    expect(walkers.all).toHaveLength(room)
  }
})

test("a long wait, as in a hidden tab, moves each penguin one step at most", () => {
  const { walkers } = field()
  walkers.settle(5)
  for (let i = 0; i < 20; i++) {
    const before = walkers.all.map(({ toX, toZ }) => ({ toX, toZ }))
    walkers.advance(3600)
    for (const [k, { toX, toZ, progress }] of walkers.all.entries()) {
      expect(Math.abs(toX - before[k]!.toX) + Math.abs(toZ - before[k]!.toZ)).toBeLessThanOrEqual(1)
      expect(progress).toBeLessThan(1)
    }
  }
})

test("one penguin in fifty has a pet, which keeps up with it without leaping", () => {
  const { walkers } = field()
  vi.spyOn(Math, "random").mockReturnValue(0.0201)
  walkers.settle(1)
  expect(walkers.all[0]!.pet).toBeUndefined()
  walkers.all = []
  vi.mocked(Math.random).mockReturnValue(0.0199)
  walkers.settle(1)
  seedChance()

  const [walker] = walkers.all
  const pet = walker!.pet!
  const start = { ...pet }
  const pulls: { heading: number; toPenguin: number }[] = []
  let farthest = 0
  for (let i = 0; i < 2000; i++) {
    const before = { ...pet }
    walkers.advance(0.05)
    expect(Math.hypot(pet.x - before.x, pet.z - before.z)).toBeLessThan(0.1)
    const { fromX, fromZ, toX, toZ, progress } = walker!
    const x = fromX + (toX - fromX) * progress
    const z = fromZ + (toZ - fromZ) * progress
    expect(Math.hypot(x - pet.x, z - pet.z)).toBeLessThan(PET_DISTANCE + 0.001)
    if (pet.x !== before.x || pet.z !== before.z) pulls.push({ ...pet, toPenguin: Math.atan2(x - pet.x, z - pet.z) })
    farthest = Math.max(farthest, Math.hypot(pet.x - start.x, pet.z - start.z))
  }
  expect(farthest).toBeGreaterThan(1)
  for (const { heading, toPenguin } of pulls) expect(Math.cos(heading - toPenguin)).toBeCloseTo(1) // looks at the penguin
})

/** How high a lane is that has a step up in the middle. */
const height = (x: number) => (x >= 3 ? 0.15 : 0)

test("penguins and their pets go up and down with the ground they walk on", () => {
  const lane = new Walkers(SIZE, (x, z) => (z === 0 && x >= 0 && x < SIZE ? 1 : 0), height)
  vi.mocked(Math.random).mockReturnValue(0.01) // it has a pet
  lane.settle(1)
  seedChance()
  const [walker] = lane.all as [Walker]
  const pet = walker.pet!
  expect(pet.y).toBe(height(walker.fromX))
  const seen = new Set<number>()
  const petHeights = new Set<number>()
  for (let i = 0; i < 1000; i++) {
    lane.advance(0.1)
    expect(walker.toY).toBe(height(walker.toX))
    expect(walker.fromY).toBe(height(walker.fromX))
    seen.add(walker.toY)
    expect(pet.y).toBeGreaterThanOrEqual(0)
    expect(pet.y).toBeLessThanOrEqual(0.15)
    if (walker.fromX >= 5 || walker.fromX <= 0) petHeights.add(Number(pet.y.toFixed(2)))
  }
  expect([...seen].toSorted()).toEqual([0, 0.15])
  expect(petHeights).toEqual(new Set([0, 0.15]))
})

/** Something to do at a place in front of the field, entered at so many tiles to the right: a stop there, or a ride past. */
const doing = (name: string, i: number, headcount: Headcount, what: "stop" | "ride" = "stop"): Hangout => {
  const door = { x: i, z: 2 }
  const stay = { pose: "stand", seconds: 20, heading: 0 } as const
  const there = { x: i, y: 0, z: 3 }
  const steps = what === "stop" ? [{ ...there, stay }] : [there, { ...there, z: 13 }, there]
  return { key: `${name}:${i}`, door, pets: true, place: { name, headcount }, steps: [...steps, { ...door, y: 0 }] }
}

const wide = () => new Walkers(SIZE, (x, z) => Number(Math.abs(x) <= SIZE && Math.abs(z) <= 2))
const DOORS = [-4, -3, -2, -1, 0, 1]
const isThere = ({ outing }: Walker) => outing !== undefined && outing.step >= 0

/** How many are at the only place there is, over ten minutes. */
function countsAt(walkers: Walkers) {
  return Array.from({ length: 6000 }, () => {
    walkers.advance(0.1)
    return walkers.all.filter(isThere).length
  })
}
const share = (counts: number[], is: (count: number) => boolean) => counts.filter(is).length / counts.length

test("a place is seldom left with fewer penguins than it is to have, and never gets more", () => {
  const walkers = wide()
  walkers.settle(
    14,
    DOORS.map((i) => doing("here", i, [2, 4])),
  )
  expect(walkers.all.filter(isThere).length).toBeGreaterThanOrEqual(2)
  const counts = countsAt(walkers)
  expect(Math.max(...counts)).toBe(4)
  expect(share(counts, (count) => count < 2)).toBeLessThan(0.25)
})

test("those who ride about at a place without stopping count as there, so no more are called than it needs", () => {
  const walkers = wide()
  walkers.settle(
    8,
    DOORS.map((i) => doing("here", i, [2, 6], "ride")),
  )
  expect(share(countsAt(walkers), (count) => count >= 5)).toBeLessThan(0.5)
})

/** Busy dancing for a long time on a tile so far to the right. */
const dancingAt = (x: number) => {
  const rest = { pose: "dance", time: 0, seconds: 100, distance: 0 } as const
  return { fromX: x, toX: x, fromZ: 0, toZ: 0, progress: 0, rest }
}

test("where a place has too few, the nearest penguin is called, but none with a pet to where pets may not come", () => {
  const walkers = wide()
  walkers.settle(3)
  for (const [i, x] of [4, 0, -6].entries()) Object.assign(walkers.all[i]!, dancingAt(x), { pet: undefined })
  walkers.all[0]!.pet = petAt({ x: 4, y: 0, z: 0, heading: 0 }, 0)
  const hangout = { ...doing("here", 5, [1, 1]), pets: false }
  walkers.settle(3, [hangout])
  for (let i = 0; i < 11; i++) walkers.advance(0.1)
  expect(walkers.all.map(({ outing }) => outing?.hangout)).toEqual([undefined, hangout, undefined])
})

test("new penguins start out at what they can be busy with, though a place has too few for good", () => {
  const rides = DOORS.slice(0, 3).map((i) => doing("rides", i, [2, 3], "ride")) // nobody starts out in the middle of one
  const { place: _, ...bench } = doing("bench", 1, [0, 1])
  const starts = Array.from({ length: 40 }, () => {
    const walkers = wide()
    walkers.settle(4, [...rides, bench])
    return walkers.all.some(({ outing }) => outing?.hangout.key === bench.key)
  })
  expect(starts.filter(Boolean).length).toBeGreaterThan(20)
})
