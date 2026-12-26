import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import type { Walker } from "../../src/sim/cast"
import { type Along, BELT_SPEED, CABLE_SPEED, liftOf } from "../../src/sim/lift"
import { TOWN } from "../../src/sim/town"
import { Walkers } from "../../src/sim/walkers"
import { type Point, surfaceOf, trianglesOf } from "./glb"
import { seedChance } from "./luck"
import { drawn, EVERYTHING, startLife } from "./stage"
import { atTheMiddle, standingTriangles } from "./walks"

// Sled Mountain's chairlift and tow belt, as they are drawn.

vi.mock("../../src/render/snowfall", () => ({ createSnowfall: () => ({ snow: new THREE.Group(), fall: () => {} }) }))
beforeEach(seedChance)
afterEach(() => {
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

const MOUNTAIN = TOWN.find(({ type }) => type === "sledMountain")!
const LIFT = liftOf(MOUNTAIN)
/** From frames of a fast screen to the longest there are. */
const FRAMES = [1 / 60, 0.25, 0.5]

/** How far from the line of the belt something is. */
function offBelt(at: THREE.Vector3) {
  const [low, high] = [pointOf(LIFT.belt, 0), pointOf(LIFT.belt, LIFT.belt.length)]
  return new THREE.Line3(low, high).closestPointToPoint(at, true, new THREE.Vector3()).distanceTo(at)
}

/** The living island, with what moves at the lift, and all penguins in the order in which they are drawn. */
function watchLift(wantsLessMotion = false) {
  const settle = vi.spyOn(Walkers.prototype, "settle")
  const { advance, penguins, gearMesh, bits } = startLife(EVERYTHING, wantsLessMotion)
  const walkers = settle.mock.contexts.at(-1) as Walkers
  const boxes = bits.find(({ geometry }) => geometry.type === "BoxGeometry")!
  return {
    advance,
    walkers,
    penguins: () => drawn(penguins),
    chairs: () => drawn(gearMesh("liftChair")),
    /** Those on the belt, from the lowest up. */
    tubes: () => byHeight(drawn(gearMesh("tube")).filter((at) => offBelt(at) < 0.02)),
    bars: () => byHeight(drawn(boxes).filter((at) => offBelt(at) < 0.08)),
    spokes: () => LIFT.wheels.map((wheel) => drawn(boxes).filter((at) => at.distanceTo(vector(wheel)) < wheel.reach)),
  }
}

const vector = ({ x, y, z }: { x: number; y: number; z: number }) => new THREE.Vector3(x, y, z)
const pointOf = (track: typeof LIFT.belt, along: number) =>
  vector(track.locate(along, { x: 0, y: 0, z: 0, heading: 0, steep: 0 }))
const byHeight = (all: THREE.Vector3[]) => all.toSorted((a, b) => a.y - b.y)
/** The number of the nearest one, and how far away it is. */
function nearest(at: THREE.Vector3, all: THREE.Vector3[]) {
  const far = all.map((other) => other.distanceTo(at))
  return { index: far.indexOf(Math.min(...far)), far: Math.min(...far) }
}

/** Where a penguin is. */
function placeOf(walkers: Walkers, walker: Walker) {
  const at = new THREE.Vector3()
  walkers.locate(walker, at)
  return at
}
/** Whether a penguin waits for a chair or is on its way up, and whether it is in line for one. */
const isAtLift = ({ outing, rest }: Walker) =>
  rest !== undefined && outing?.hangout.steps[outing.step]?.stay?.lift !== undefined
const isInLine = ({ outing, rest }: Walker) =>
  outing?.hangout.steps[outing.step]?.alone === true && rest?.pose !== "sit" && rest?.pose !== "hop"

test.each(FRAMES)("chairs go round all the time, up one side and down the other, in frames of %f s", (seconds) => {
  const { advance, chairs } = watchLift()
  let before = chairs()
  expect(before.length).toBeGreaterThanOrEqual(6)
  for (let frame = 0; frame < 60; frame++) {
    advance(seconds)
    const now = chairs()
    expect(now).toHaveLength(before.length)
    const moves = now.map((at) => {
      // The one that was there before, a little less far along.
      const from = before[nearest(at, before).index]!
      return { far: at.distanceTo(from), up: at.y - from.y }
    })
    for (const { far } of moves) {
      expect(far, "how far each goes").toBeGreaterThan(CABLE_SPEED * seconds * 0.8)
      expect(far, "how far each goes").toBeLessThan(CABLE_SPEED * seconds * 1.05)
    }
    expect(moves.filter(({ up }) => up > 0.3 * far(seconds)).length, "go up").toBeGreaterThanOrEqual(2)
    expect(moves.filter(({ up }) => up < -0.3 * far(seconds)).length, "go down").toBeGreaterThanOrEqual(2)
    for (const [i, at] of now.entries()) expect(nearest(at, now.toSpliced(i, 1)).far, "apart").toBeGreaterThan(0.8)
    before = now
  }
})
const far = (seconds: number) => CABLE_SPEED * seconds

test.each(FRAMES)("penguins ride up in chairs of their own and get off on the summit, in frames of %f s", (seconds) => {
  const { advance, walkers, penguins, chairs } = watchLift()
  let before = new Map<Walker, THREE.Vector3>()
  const [leaps, seats, heights]: [number[], { beside: number; seen: number }[], number[]] = [[], [], []]
  let mostInOne = 0
  for (let time = 0; time < 90; time += seconds) {
    advance(seconds)
    const now = new Map(walkers.all.filter(isAtLift).map((walker) => [walker, placeOf(walkers, walker)]))
    // How far each gets in a frame, also as it leaves.
    for (const [walker, last] of before) leaps.push(placeOf(walkers, walker).distanceTo(last))
    for (const walker of before.keys()) if (!now.has(walker)) heights.push(placeOf(walkers, walker).y)
    before = now
    const riders = [...now].filter(([{ rest }]) => rest?.pose === "sit").map(([, at]) => at)
    const [all, feet] = [chairs(), penguins()]
    const taken = riders.map((at) => nearest(at, all))
    for (const [i, { far: beside }] of taken.entries()) seats.push({ beside, seen: nearest(riders[i]!, feet).far })
    mostInOne = Math.max(mostInOne, ...taken.map(({ index }) => taken.filter((other) => other.index === index).length))
  }
  expect(heights.length, "how many got off").toBeGreaterThanOrEqual(3)
  for (const height of heights) expect(height, "where they got off").toBeCloseTo(3.86 * MOUNTAIN.size, 1)
  expect(Math.max(...leaps), "how far anybody got in a frame").toBeLessThan(5.5 * seconds)
  expect(Math.max(...seats.map(({ beside }) => beside)), "from a rider to its chair").toBeLessThan(0.1)
  expect(Math.max(...seats.map(({ seen }) => seen)), "from there to where it is drawn").toBeLessThan(0.15)
  expect(mostInOne).toBe(1)
})

/** How far something is ahead of somewhere, and to its side. */
const seenFrom = (from: Along, { x, z }: THREE.Vector3) => {
  const [dx, dz, sin, cos] = [x - from.x, z - from.z, Math.sin(from.heading), Math.cos(from.heading)]
  return { ahead: dx * sin + dz * cos, side: Math.abs(dx * cos - dz * sin) }
}

test("penguins ride face forward, and hop on and off without going through a seat", () => {
  const { advance, walkers } = watchLift()
  const { chairs, chairGap } = LIFT
  const before = new Map<Walker, Along>()
  const [forward, clear]: [number[], number[]] = [[], []]
  for (let time = 0; time < 60; time += 1 / 60) {
    advance(1 / 60)
    for (const walker of walkers.all.filter(isAtLift)) {
      const [at, last] = [placeOf(walkers, walker), before.get(walker)]
      const { heading, rest } = walker
      before.set(walker, { x: at.x, y: at.y, z: at.z, heading, steep: 0 })
      if (last && rest!.pose === "sit") forward.push(seenFrom(last, at).ahead)
      if (rest!.pose !== "hop") continue
      for (let along = (walkers.clock * CABLE_SPEED) % chairGap; along < chairs.length; along += chairGap) {
        const seat = chairs.locate(along, { x: 0, y: 0, z: 0, heading: 0, steep: 0 })
        const { ahead, side } = seenFrom(seat, at)
        const isAsHigh = at.y < seat.y - 0.06 && at.y > seat.y - 0.46
        if (isAsHigh && side < 0.3 && ahead > -0.4) clear.push(ahead)
      }
    }
  }
  expect(Math.min(...forward), "how far ahead they ride in a frame").toBeGreaterThan(0)
  // A seat reaches 0.09 ahead of whoever sits on it.
  expect(Math.min(...clear), "how far ahead of a seat they pass it").toBeGreaterThan(0.09 + 0.1)
})

test("those who wait for a chair stand in line", () => {
  const { advance, walkers } = watchLift()
  let [waited, nearestTwo] = [0, Infinity]
  for (let time = 0; time < 400 || (waited === 0 && time < 4000); time += 0.1) {
    advance(0.1)
    const waiting = walkers.all.filter((walker) => isInLine(walker)).map((walker) => placeOf(walkers, walker))
    if (waiting.length > 1) waited++
    for (const [i, at] of waiting.entries()) nearestTwo = Math.min(nearestTwo, nearest(at, waiting.toSpliced(i, 1)).far)
  }
  expect(waited).toBeGreaterThan(0)
  expect(nearestTwo).toBeGreaterThan(0.34) // as wide as a penguin
})

test.each(FRAMES)("tubes and bars go up the belt together, in frames of %f s", (seconds) => {
  const { advance, tubes, bars } = watchLift()
  const apart = () => tubes().map((at) => nearest(at, bars()).far)
  const [first] = apart()
  for (let frame = 0; frame < 40; frame++) {
    const before = tubes()
    expect(before.length).toBeGreaterThanOrEqual(3)
    advance(seconds)
    for (const at of tubes().slice(1)) {
      const from = before[nearest(at, before).index]!
      expect(at.distanceTo(from), "how far each goes").toBeCloseTo(BELT_SPEED * seconds, 2)
      expect(at.y).toBeGreaterThan(from.y)
    }
    for (const each of apart().slice(1, -1)) expect(each, "from a tube to a bar").toBeCloseTo(first!, 1)
  }
})

test("the wheels turn with the cable", () => {
  const { advance, spokes } = watchLift()
  const before = spokes()
  advance(0.1)
  for (const [i, { x, y, z, reach }] of LIFT.wheels.entries()) {
    expect(before[i]!.length).toBeGreaterThan(3)
    for (const at of before[i]!) {
      const turned = at
        .clone()
        .sub(vector({ x, y, z }))
        .applyAxisAngle(new THREE.Vector3(0, 1, 0), far(0.1) / reach)
      expect(nearest(turned.add(vector({ x, y, z })), spokes()[i]!).far).toBeLessThan(0.01)
    }
  }
})

test("with reduced motion, chairs and tubes stand still", () => {
  const { advance, chairs, tubes } = watchLift(true)
  const before = [chairs(), tubes()]
  expect(before[0]!.length).toBeGreaterThanOrEqual(6)
  advance(3)
  expect([chairs(), tubes()]).toEqual(before)
})

/** How high the mountain and all that stands on it, also at Christmas, is there. */
function mountainSurface() {
  const decorations = trianglesOf("holiday/sledMountain").map((corners) =>
    corners.map((corner) => corner.map((each) => each * MOUNTAIN.size) as Point),
  )
  return surfaceOf([...(standingTriangles("sledMountain") as Point[][]), ...decorations])
}

test("chairs clear the mountain and all that stands on it all the way round", () => {
  const surface = mountainSurface()
  const { chairs } = liftOf(atTheMiddle("sledMountain"))
  for (let along = 0; along < chairs.length; along += 0.05) {
    const { x, y, z, heading } = chairs.locate(along, { x: 0, y: 0, z: 0, heading: 0, steep: 0 })
    for (const side of [-0.22, -0.165, -0.11, -0.055, 0, 0.055, 0.11, 0.165, 0.22])
      for (const ahead of [-0.2, 0, 0.13]) {
        const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
        const under = surface([x + sin * ahead + cos * side, y, z + cos * ahead - sin * side], 0.21)
        expect(under, `under a chair ${along.toFixed(2)} along`).toBeLessThan(y - 0.055)
      }
  }
})

test("tubes clear the snow all the way up the belt", () => {
  const surface = mountainSurface()
  const { belt } = liftOf(atTheMiddle("sledMountain"))
  for (let along = 0.3; along < belt.length - 0.3; along += 0.1) {
    const { x, y, z, heading, steep } = belt.locate(along, { x: 0, y: 0, z: 0, heading: 0, steep: 0 })
    for (let angle = 0; angle < 360; angle += 30) {
      const [side, ahead] = [0.28 * Math.cos((angle * Math.PI) / 180), 0.28 * Math.sin((angle * Math.PI) / 180)]
      const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
      const [level, up] = [ahead * Math.cos(steep), y + ahead * Math.sin(steep)]
      const under = surface([x + sin * level + cos * side, up, z + cos * level - sin * side], 0.3)
      expect(under, `beside a tube ${along.toFixed(1)} along`).toBeLessThan(up + 0.08) // the belt's edge is that high
    }
  }
})
