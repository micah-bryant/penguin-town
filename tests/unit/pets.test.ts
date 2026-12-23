import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { type Hangout, type Point3 } from "../../src/sim/outdoors"
import { movePet, type Pet, petAt } from "../../src/sim/pets"
import type { Thing } from "../../src/sim/layout"
import { currentStep, PET_DISTANCE, type Walker } from "../../src/sim/cast"
import { Walkers } from "../../src/sim/walkers"
import type { Point } from "./glb"
import { atTheMiddle, doingAt, standingPoints, standingTriangles } from "./walks"

// At the Pet Park, everything is done with a pet: a penguin's own, or the one that lives there.

const PARK: Thing = atTheMiddle("petPark")
const visits = doingAt(PARK)
const named = visits.map((each) => [each.key, each] as const)
const FRAME = 1 / 60

beforeEach(() => void vi.spyOn(Math, "random").mockReturnValue(0.9)) // no pet of its own, not out yet, and no idle hops
afterEach(() => void vi.restoreAllMocks())

const apart = (a: Point3, b: Point3) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z)

interface Moment {
  penguin: Point3
  heading: number
  pet: Pet | undefined
  /** The pet that lives by it, wherever that is. */
  resident: Pet
  step: number
  pose: string | undefined
}

/** Everything a penguin does from the door of a place and back out of it, frame by frame. */
function visit(hangout: Hangout, own?: Pet): { moments: Moment[]; walkers: Walkers; walker: Walker } {
  const walkers = new Walkers(5, () => 1)
  walkers.settle(1, [hangout])
  const walker = walkers.all[0]!
  const { x, z } = hangout.door!
  Object.assign(walker, {
    fromX: x,
    toX: x,
    fromZ: z,
    toZ: z,
    rest: undefined,
    progress: 1,
    outing: { hangout, step: -1 },
  })
  walker.pet = own
  const moments: Moment[] = []
  while (walker.outing) {
    walkers.advance(FRAME)
    const { fromX, fromY, fromZ, toX, toY, toZ, progress, heading, pet, rest } = walker
    moments.push({
      penguin: {
        x: fromX + (toX - fromX) * progress,
        y: fromY + (toY - fromY) * progress,
        z: fromZ + (toZ - fromZ) * progress,
      },
      heading,
      pet: pet && { ...pet, route: [...pet.route] },
      resident: { ...walkers.residents.get(hangout.key)! },
      step: walker.outing?.step ?? Infinity,
      pose: rest?.pose,
    })
    if (moments.length > 20_000) throw new Error("It never left")
  }
  return { moments, walkers, walker }
}

const ownPet = ({ door }: Hangout) => petAt({ ...door!, y: 0, z: door!.z + PET_DISTANCE, heading: 0 }, 0)

test("there are six things to do, each with a pet of its own waiting there", () => {
  expect(visits).toHaveLength(6)
  const walkers = new Walkers(5, () => 1)
  walkers.settle(0, visits)
  const homes = [...walkers.residents.values()]
  expect(homes).toHaveLength(6)
  for (const [i, { x, y, z }] of homes.entries()) {
    expect({ x, y, z }).toMatchObject({ x: visits[i]!.pet!.home.x, y: 0, z: visits[i]!.pet!.home.z })
    for (const other of homes.slice(i + 1)) expect(apart(homes[i]!, other)).toBeGreaterThan(0.3)
  }
})

test.each(named)("%s is done with the pet that lives there, which goes home by itself afterwards", (_, hangout) => {
  const { moments, walkers, walker } = visit(hangout)
  const { home, meet, part } = hangout.pet!
  const together = moments.filter(({ step }) => step > meet && step <= part)
  for (const { pet, resident } of together) expect(pet).toMatchObject({ x: resident.x, z: resident.z })
  const doing = hangout.steps.flatMap(({ stay }, i) => (stay ? [i] : []))
  expect(Math.min(...doing)).toBeGreaterThan(meet)
  expect(Math.max(...doing)).toBeLessThan(part)
  expect(walker.pet).toBeUndefined()
  for (let i = 0; i < 120; i++) walkers.advance(FRAME)
  const back = walkers.residents.get(hangout.key)!
  expect(back).toMatchObject({ x: home.x, y: home.y, z: home.z })
  expect(Math.cos(back.heading - home.heading)).toBeCloseTo(1)
})

test.each(named)("a penguin with a pet does %s with that one, while the other stays at home", (_, hangout) => {
  const own = ownPet(hangout)
  const { moments, walker } = visit(hangout, own)
  expect(walker.pet).toBe(own)
  const { x, z } = hangout.pet!.home
  for (const { resident } of moments) expect(resident).toMatchObject({ x, z })
})

test.each(named)("at %s, the pet never leaps", (_, hangout) => {
  const { moments } = visit(hangout)
  for (const [i, { resident }] of moments.slice(1).entries())
    expect(apart(resident, moments[i]!.resident)).toBeLessThan(3.01 * FRAME)
})

test.each(named)("at %s, the penguin plays with its pet close by, and they look at each other", (_, hangout) => {
  const { moments } = visit(hangout)
  // Once it has had a second to turn round and for the pet to come.
  const playing = moments.filter(({ pose }, i) => pose === "pet" && moments[i - 60]?.pose === "pet")
  expect(playing.length).toBeGreaterThan(60)
  const hops = new Set<number>()
  for (const { penguin, heading, pet } of playing) {
    const [dx, dz] = [pet!.x - penguin.x, pet!.z - penguin.z]
    expect(Math.hypot(dx, dz)).toBeGreaterThan(0.25)
    expect(Math.hypot(dx, dz)).toBeLessThan(PET_DISTANCE + 0.01)
    expect(Math.cos(heading - Math.atan2(dx, dz))).toBeCloseTo(1)
    expect(Math.cos(pet!.heading - Math.atan2(-dx, -dz))).toBeCloseTo(1)
    hops.add(Math.floor(pet!.hops))
  }
  expect(hops.size).toBeGreaterThan(2)
})

const [points, triangles] = [standingPoints("petPark"), standingTriangles("petPark")]

/** How high the ground is under a pet: the highest part of the model no more than `above` over it, or the snow. */
function groundUnder({ x, y, z }: Point3, above = 0.06) {
  let highest = 0
  for (const corners of triangles) {
    const [[ax, ay, az], [bx, by, bz], [cx, cy, cz]] = corners as [Point, Point, Point]
    const area = (bx - ax) * (cz - az) - (cx - ax) * (bz - az)
    if (Math.abs(area) < 1e-9) continue
    const b = ((x - ax) * (cz - az) - (cx - ax) * (z - az)) / area
    const c = ((bx - ax) * (z - az) - (x - ax) * (bz - az)) / area
    if (b < 0 || c < 0 || b + c > 1) continue
    const up = ay + b * (by - ay) + c * (cy - ay)
    if (up <= y + above) highest = Math.max(highest, up)
  }
  return highest
}

test.each(named)(
  "at %s, the pet goes round the model, not through it, and touches the ground between hops",
  (_, hangout) => {
    const { moments } = visit(hangout)
    const inside = new Set<string>()
    let last: Point3 = { x: NaN, y: NaN, z: NaN }
    let aloft = 0
    let longest = 0
    for (const { resident: pet, step } of moments.filter((__, i) => i % 3 === 0)) {
      if (pet.x === last.x && pet.z === last.z) continue
      last = pet
      const where = [pet.x, -pet.z, pet.y].map((each) => each.toFixed(2)).join()
      // How high its middle is: it is a ball with some fluff around it.
      const middle = pet.y + 0.11
      if (points.some(([x, y, z]) => (x - pet.x) ** 2 + (y - middle) ** 2 + (z - pet.z) ** 2 < 0.08 ** 2))
        inside.add(where)
      const isCarried = hangout.steps[step]?.lap
      // Over the edge of a step, it is a little above the ground for a moment.
      aloft = !isCarried && pet.y - groundUnder(pet) > 0.05 * PARK.size ? aloft + 3 * FRAME : 0
      longest = Math.max(longest, aloft)
    }
    expect([...inside]).toEqual([])
    expect(longest).toBeLessThan(0.5 * PARK.size) // over the gap between the boulder and the boardwalk
  },
)

test("on the ropes, the pet sits in the penguin's lap", () => {
  const ride = visits.find(({ steps }) => steps.some(({ lap }) => lap))!
  const { moments } = visit(ride)
  const riding = moments.filter(({ step }) => ride.steps[step]?.lap && ride.steps[step]!.gait === "sit")
  expect(riding.length).toBeGreaterThan(30)
  for (const { penguin, pet } of riding) {
    expect(pet!.y - penguin.y).toBeCloseTo(0.08)
    expect(Math.hypot(pet!.x - penguin.x, pet!.z - penguin.z)).toBeCloseTo(0.2)
  }
})

test("a pet slides down the slide again and again", () => {
  const slide = visits.find(({ steps }) => steps.some(({ stay }) => stay?.pet?.some((stop) => stop.slide)))!
  const { moments } = visit(slide)
  const isOnTop = moments.map(({ pet }) => pet !== undefined && pet.y > 1)
  expect(isOnTop.filter((top, i) => top && !isOnTop[i - 1])).toHaveLength(3)
})

test("penguins that start out busy there have their pet with them", () => {
  for (const hangout of visits)
    for (const share of [0, 0.3, 0.6, 0.99]) {
      vi.mocked(Math.random).mockReturnValue(0.2).mockReturnValueOnce(0.5).mockReturnValueOnce(0.5) // speed, heading
      vi.mocked(Math.random).mockReturnValueOnce(0.2).mockReturnValueOnce(0).mockReturnValueOnce(share) // out, visit, step
      const walkers = new Walkers(5, () => 1)
      walkers.settle(1, [hangout])
      const [walker] = walkers.all
      expect(walker!.outing!.step).toBeGreaterThan(hangout.pet!.meet)
      expect(walker!.pet).toBe(walkers.residents.get(hangout.key))
      expect(apart(walker!.pet!, { x: walker!.fromX, y: walker!.fromY, z: walker!.fromZ })).toBeLessThan(0.75)
      expect(currentStep(walker!)!.stay).toBeDefined()
    }
})

/** Every point a pet goes to by itself. */
const routes = ({ steps }: Hangout) => steps.flatMap(({ stay }) => stay?.pet ?? [])

test("pets keep to the park however it is turned", () => {
  for (const turn of [30, -75, 180]) {
    const turned = doingAt({ ...PARK, x: 3, z: -4, turn })
    for (const [i, hangout] of turned.entries()) {
      const angle = (turn * Math.PI) / 180
      const back = ({ x, y, z }: Point3): Point3 => ({
        x: (x - 3) * Math.cos(angle) - (z + 4) * Math.sin(angle),
        y,
        z: (x - 3) * Math.sin(angle) + (z + 4) * Math.cos(angle),
      })
      expect(apart(back(hangout.pet!.home), visits[i]!.pet!.home)).toBeLessThan(1e-9)
      for (const [k, stop] of routes(hangout).entries())
        expect(apart(back(stop), routes(visits[i]!)[k]!)).toBeLessThan(1e-9)
    }
  }
})

test("a pet that gets to within a hair of the end of its way has arrived", () => {
  const pet = petAt({ x: 0, y: 0, z: 0, heading: 0 }, 0)
  movePet(pet, FRAME, { x: 1, y: 0, z: 0 })
  const step = pet.x
  Object.assign(pet, { x: 0, route: [{ x: 30 * step + 5e-7, y: 0, z: 0 }] })
  for (let i = 0; i < 40; i++) movePet(pet, FRAME)
  expect(pet.route).toEqual([])
})
