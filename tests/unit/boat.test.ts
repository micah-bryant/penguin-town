import * as THREE from "three"
import { beforeEach, expect, test } from "vitest"
import { REACH } from "../../src/life"
import { BoatLayer } from "../../src/render/boat"
import { Bits } from "../../src/render/held"
import { PropLayer } from "../../src/render/props"
import { BOAT_SIZE, HITCH, rideAt, RIDE_SECONDS, ROPE } from "../../src/sim/boat"
import { beyondSnow, SEA_LEVEL } from "../../src/sim/coast"
import { PLAY_SPOTS } from "../../src/sim/layout"
import { hangoutsAt } from "../../src/sim/outdoors"
import { seenFrom } from "../../src/sim/shapes"
import { distanceFrom, isOpen, TOWN, wayTo } from "../../src/sim/town"
import { currentStep, type Walker } from "../../src/sim/cast"
import { Walkers } from "../../src/sim/walkers"
import { seedChance } from "./luck"
import { standingPoints } from "./walks"

// The Dock's speedboat, and the tube behind it.

beforeEach(seedChance)

const DOCK = TOWN.find(({ type }) => type === "dock")!
const MOMENTS = Array.from({ length: Math.ceil(RIDE_SECONDS * 20) + 1 }, (_, i) => rideAt(DOCK, i / 20))
/** Half as wide and as long as the boat is, and from the middle of the tube to its rim. */
const [HALF_WIDTH, HALF_LENGTH, TUBE_REACH] = [0.4 * BOAT_SIZE, 0.87 * BOAT_SIZE, 0.33]

/** The corners of the boat, and points round the tube. */
function outlinesOf({ boat, tube }: (typeof MOMENTS)[number]) {
  const [sin, cos] = [Math.sin(boat.heading), Math.cos(boat.heading)]
  const hull = [-1, 0, 1].flatMap((along) =>
    [-1, 1].map((side): [number, number] => {
      const [ahead, left] = [along * HALF_LENGTH, side * HALF_WIDTH]
      return [boat.x + sin * ahead + cos * left, boat.z + cos * ahead - sin * left]
    }),
  )
  const rim = Array.from({ length: 8 }, (_, k): [number, number] => {
    const angle = (k * Math.PI) / 4
    return [tube.x + Math.cos(angle) * TUBE_REACH, tube.z + Math.sin(angle) * TUBE_REACH]
  })
  return { hull, rim }
}

test("the whole ride is over the sea, away from the snow, and clear of everything there", () => {
  const others = TOWN.filter((thing) => thing !== DOCK)
  // Swimmers, and penguins fishing, surfing or out on the Iceberg.
  const atSea = hangoutsAt([...others, ...PLAY_SPOTS], wayTo)
    .flatMap(({ steps }) => steps)
    .filter(({ x, z }) => beyondSnow(x, z) > 0.4)
  expect(atSea.length).toBeGreaterThan(20)
  for (const [i, moment] of MOMENTS.entries()) {
    const { hull, rim } = outlinesOf(moment)
    for (const spot of [...hull, ...rim]) {
      const where = `${(i / 20).toFixed(1)} s, at ${spot.map((each) => each.toFixed(1)).join(", ")}`
      // The beach is under water 0.4 from the snow. Only by the pier does the boat come as near as this.
      expect(beyondSnow(...spot), where).toBeGreaterThan(distanceFrom(DOCK, spot) === 0 ? 0.5 : 1)
      expect(Math.min(...others.map((thing) => distanceFrom(thing, spot))), where).toBeGreaterThan(1)
      expect(Math.min(...atSea.map(({ x, z }) => Math.hypot(x - spot[0], z - spot[1]))), where).toBeGreaterThan(1)
    }
  }
})

test("the boat and its tube clear the pier, its rocks and each other", () => {
  // All of the Dock that is as low as the boat, on the island, but for the ripples round its posts.
  const dock = standingPoints("dock")
    .filter(([, up]) => up > SEA_LEVEL + 0.02 && up < 0.5)
    .map(([right, , front]) => [DOCK.x + right, DOCK.z + front] as const) // it isn't turned
  expect(DOCK.turn).toBe(0)
  for (const [i, { boat, tube }] of MOMENTS.entries()) {
    const when = `${(i / 20).toFixed(1)} s`
    /** How far a point is outside the boat, seen from above. */
    const fromBoat = (spot: readonly [number, number]) => {
      const [aside, along] = seenFrom({ x: boat.x, z: boat.z, turn: (boat.heading * 180) / Math.PI }, spot)
      return Math.hypot(Math.max(0, Math.abs(aside) - HALF_WIDTH), Math.max(0, Math.abs(along) - HALF_LENGTH))
    }
    const near = dock.filter(
      ([x, z]) => Math.min(Math.hypot(x - boat.x, z - boat.z), Math.hypot(x - tube.x, z - tube.z)) < 1,
    )
    expect(near.filter((spot) => fromBoat(spot) === 0).length, `points of the Dock in the boat, ${when}`).toBe(0)
    const inTube = near.filter(([x, z]) => Math.hypot(x - tube.x, z - tube.z) < TUBE_REACH)
    expect(inTube.length, `points of the Dock in the tube, ${when}`).toBe(0)
    expect(fromBoat([tube.x, tube.z]), `from the boat to the tube, ${when}`).toBeGreaterThan(TUBE_REACH)
  }
})

test("the tube stays within its rope, comes along with the boat, and swings out wide in the turns", () => {
  let widest = 0
  for (const { boat, tube, speed } of MOMENTS) {
    const [dx, dz] = [tube.x - boat.x, tube.z - boat.z]
    const [sin, cos] = [Math.sin(boat.heading), Math.cos(boat.heading)]
    expect(Math.hypot(dx + sin * HITCH, dz + cos * HITCH)).toBeLessThan(ROPE + 0.02)
    expect(tube.y).toBeGreaterThanOrEqual(SEA_LEVEL - 0.05 - 1e-9)
    if (speed > 2.5) widest = Math.max(widest, Math.abs(dx * cos - dz * sin))
  }
  expect(widest).toBeGreaterThan(1.5)
  const furthest = MOMENTS.map(({ tube }) => Math.hypot(tube.x - DOCK.x, tube.z - DOCK.z))
  expect(Math.max(...furthest)).toBeGreaterThan(10)
})

test("the boat and its tube move and turn smoothly, lean into the turns, and end where they began", () => {
  for (const [i, { boat, tube, speed }] of MOMENTS.slice(1).entries()) {
    const before = MOMENTS[i]!
    expect(Math.hypot(boat.x - before.boat.x, boat.z - before.boat.z)).toBeLessThan(4 / 20)
    expect(Math.hypot(tube.x - before.tube.x, tube.z - before.tube.z)).toBeLessThan(8 / 20)
    const turn = Math.sin(boat.heading - before.boat.heading)
    expect(Math.abs(turn), `${i / 20} s`).toBeLessThan(0.16)
    const isLeaning = speed > 2 && Math.abs(boat.lean) > 0.15
    expect(isLeaning && Math.sign(boat.lean) === Math.sign(turn), `${i / 20} s, out of the turn`).toBe(false)
  }
  const [first, last] = [MOMENTS[0]!, MOMENTS.at(-1)!]
  for (const craft of ["boat", "tube"] as const)
    for (const key of ["x", "y", "z"] as const) expect(last[craft][key]).toBeCloseTo(first[craft][key], 1)
  expect(Math.cos(last.boat.heading - first.boat.heading)).toBeCloseTo(1, 3)
  expect(Math.cos(last.tube.heading - first.tube.heading)).toBeCloseTo(1, 2)
})

const appeal = (x: number, z: number) => (isOpen(x, z) ? 1 : 0)

/** Whether a penguin is in or on its way to or from the boat, and what it does there if it sits in it. */
const trip = ({ outing }: Walker) =>
  outing !== undefined && outing.step >= 0 && outing.hangout.steps.some(({ stay }) => stay?.aboard)
const partOf = (walker: Walker) => (walker.rest ? currentStep(walker)?.stay?.aboard : undefined)

test("the boat leaves with a driver and one on the tube, nobody gets in or out while it is away, and all get out after", () => {
  const walkers = new Walkers(REACH, appeal)
  walkers.settle(40, hangoutsAt([DOCK], wayTo), RIDE_SECONDS)
  /** Goes on until the boat leaves or is back, and tells who is in it, or getting in or out, at each moment on the way. */
  const until = (isAway: boolean) => {
    const seen: Walker[][] = []
    for (let i = 0; i < 20_000 && (walkers.sailing !== undefined) !== isAway; i++) {
      seen.push(walkers.all.filter(trip))
      walkers.advance(0.05)
    }
    return seen
  }
  for (let ride = 0; ride < 6; ride++) {
    until(true)
    expect(walkers.sailing, `ride ${ride} left`).toBe(0)
    const crew = walkers.all.filter(trip)
    expect(crew.map(partOf)).toEqual(expect.arrayContaining(["wheel", "tube"]))
    const away = until(false)
    expect(away.length).toBeGreaterThan((RIDE_SECONDS - 1) * 20)
    for (const aboard of away) {
      expect(aboard).toEqual(crew)
      expect(aboard.map(partOf)).not.toContain(undefined)
    }
    const out = new Set<Walker>()
    for (let wait = 0; wait < 2400 && out.size < crew.length; wait++) {
      walkers.advance(0.05)
      for (const walker of crew) if (!trip(walker)) out.add(walker)
    }
    expect(out.size, `got out after ride ${ride}`).toBe(crew.length)
  }
})

test("without anyone on the tube the boat stays at the pier, and with no ride to go on it always does", () => {
  const tubeless = hangoutsAt([DOCK], wayTo).filter(({ steps }) => steps.every(({ stay }) => stay?.aboard !== "tube"))
  const every = hangoutsAt([DOCK], wayTo)
  for (const [hangouts, seconds] of [
    [tubeless, RIDE_SECONDS],
    [every, 0],
  ] as const) {
    const walkers = new Walkers(REACH, appeal)
    walkers.settle(40, hangouts, seconds)
    let steering = 0
    for (let i = 0; i < 10_000; i++) {
      walkers.advance(0.05)
      steering += walkers.all.some((walker) => partOf(walker) === "wheel") ? 1 : 0
      expect(walkers.sailing).toBeUndefined()
    }
    expect(steering).toBeGreaterThan(100)
  }
})

test("penguins aboard are carried along in their seats, leaning with the boat and the tube", () => {
  const model = { geometry: new THREE.BufferGeometry(), materials: [new THREE.MeshBasicMaterial()] }
  const layer = new BoatLayer(model, DOCK)
  const [bits, tubes] = [new Bits(600), new PropLayer(model, 1)]
  const seats = hangoutsAt([DOCK], wayTo).flatMap(({ steps }) => steps.filter(({ stay }) => stay?.aboard))
  expect(seats.map(({ stay }) => stay!.aboard).toSorted()).toEqual(["stern", "tube", "wheel"])
  /** Where a penguin is as seen from what it is in, as that is drawn. */
  const seatIn = (seat: (typeof seats)[number], sailing?: number) => {
    tubes.clear()
    layer.draw(bits, tubes, sailing)
    const where = { x: seat.x, y: seat.y, z: seat.z, heading: seat.stay!.heading }
    layer.carry(where, seat.stay!.aboard!)
    const matrix = new THREE.Matrix4()
    const mesh = seat.stay!.aboard === "tube" ? tubes.mesh : layer.mesh
    mesh.getMatrixAt(0, matrix)
    return { where, inside: new THREE.Vector3(where.x, where.y, where.z).applyMatrix4(matrix.invert()) }
  }
  for (const seat of seats) {
    const { where, inside } = seatIn(seat)
    expect(where).toEqual({ x: seat.x, y: seat.y, z: seat.z, heading: seat.stay!.heading })
    let furthest = 0
    for (let time = 0; time < RIDE_SECONDS; time += 0.7) {
      const now = seatIn(seat, time)
      expect(now.inside.distanceTo(inside)).toBeLessThan(1e-4)
      furthest = Math.max(furthest, Math.hypot(now.where.x - seat.x, now.where.z - seat.z))
    }
    expect(furthest).toBeGreaterThan(10)
  }
})
