import { beforeEach, expect, test, vi } from "vitest"
import { BOAT_SIZE, rideAt } from "../../src/sim/boat"
import { catalogEntry, THING_TYPES, type ThingType } from "../../src/sim/catalog"
import { type Hangout, hangoutsAt, type Step } from "../../src/sim/outdoors"
import { seenFrom } from "../../src/sim/shapes"
import { PET_DISTANCE, type Walker } from "../../src/sim/cast"
import { CROWD, LONGEST_TRIP, Walkers } from "../../src/sim/walkers"
import { edgePointsOf } from "./glb"
import { seedChance } from "./luck"
import {
  alongTheRide,
  alongTheWay,
  atTheMiddle,
  doingAt,
  riding,
  hangoutsByEveryWay,
  inTheWay,
  pathOf,
  shown,
  sizeOn,
  standingPoints,
  STEP,
  straightFrom,
} from "./walks"

beforeEach(seedChance)

/** Every type of thing that penguins do something at. */
const PLACES = THING_TYPES.filter((type) => doingAt(atTheMiddle(type)).length > 0)

test("penguins do something at every outdoor place, and at much that stands about", () => {
  const places = THING_TYPES.filter((type) => catalogEntry(type).kind === "place")
  expect(PLACES).toEqual(expect.arrayContaining(places))
  expect(PLACES.filter((type) => catalogEntry(type).kind === "prop").length).toBeGreaterThanOrEqual(20)
})

/** How far from something that stands about penguins go for what they do there. A place they don't leave. */
const reachOf = (type: ThingType) => (catalogEntry(type).kind === "prop" ? 1.3 : 0)

test.each(PLACES)("however the %s is turned, penguins come in next to it and keep to it until they leave", (type) => {
  const { size } = catalogEntry(type)
  const [width, depth] = [catalogEntry(type).width * size, catalogEntry(type).depth * size]
  for (const turn of [0, 35, 90, 200]) {
    const thing = { type, x: 10, z: -4, turn, size }
    const outside = ({ x, z }: { x: number; z: number }) => {
      const [right, front] = seenFrom(thing, [x, z])
      return Math.max(Math.abs(right) - width / 2, Math.abs(front) - depth / 2)
    }
    // Only tiles that aren't on the place are open.
    const hangouts = hangoutsAt(
      [thing],
      straightFrom((x, z) => outside({ x, z }) > 0),
    )
    for (const door of hangouts.flatMap((hangout) => hangout.door ?? []))
      expect(outside(door), `turned ${turn}`).toBeLessThan(1.5 + reachOf(type))
    for (const step of hangouts.flatMap(({ door, steps }) => (door ? steps.slice(0, -1) : steps)))
      expect(outside(step), `turned ${turn}`).toBeLessThan(reachOf(type) + 1e-6)
  }
})

/**
 * How far above its feet a penguin may brush its own model, such as the boat's cushions it steps over or a bank of snow.
 */
const SCUFF = 0.05
/**
 * A penguin climbs onto a seat and off it. On those steps, anything within this distance of the seat (seen from above)
 * and no higher than the seat plus SCUFF is let through.
 */
const SEAT = 0.2

/** How high over the seat it may brush what is there: in a deck chair, it lies back into the cloth. */
const brushed = ({ stay }: Step) => (stay?.pose === "recline" ? 0.3 : SCUFF)
/** How a penguin holds itself on a seat. */
const SITTING = new Set(["sit", "toast", "read", "recline", "cheer", "steer", "tow"])

/** The points of a place's model, and at the Dock those of the boat that lies there too. */
function pointsOf(type: ThingType) {
  const model = standingPoints(type)
  if (type !== "dock") return model
  const { boat } = rideAt(atTheMiddle("dock"))
  expect(Math.cos(boat.heading)).toBeCloseTo(-1, 3) // its bow to the shore, so everything of it is turned halfway round
  const moored = edgePointsOf("speedboat", STEP / BOAT_SIZE).map(([x, up, z]): (typeof model)[number] => [
    boat.x - x * BOAT_SIZE,
    boat.y + up * BOAT_SIZE,
    boat.z - z * BOAT_SIZE,
  ])
  return [...model, ...moored]
}

/** Every step a penguin takes at a place that goes through its model, with a few of the points it goes through. */
function throughItsModel(type: ThingType) {
  const model = pointsOf(type)
  const blocked = new Map<string, number[][]>()
  const checked = new Set<string>() // rides go to and fro along the same legs many times
  for (const hangout of hangoutsByEveryWay(atTheMiddle(type))) {
    const path = pathOf(hangout)
    for (const [i, a] of path.slice(0, -1).entries()) {
      const b = path[i + 1]!
      // Not into the dark of the cave, down the manhole, or up inside the tower.
      if (type === "lighthouse" && [a, b].some(({ x, z }) => Math.hypot(x, z) < 0.3)) continue
      if (a.stay?.lift) continue // which tests/unit/lift.test.ts follows up
      if (a.stay?.hidden || b.stay?.hidden || (type === "manhole" && Math.min(a.y, b.y) < -0.1)) continue
      const leg = JSON.stringify([a, b])
      if (checked.has(leg)) continue
      checked.add(leg)
      const seats = [a, b].filter(({ stay }) => stay && SITTING.has(stay.pose))
      const inside = riding(b) ? alongTheRide(model, a, b, SCUFF) : alongTheWay(model, a, b, SCUFF)
      const at = shown(
        inside.filter(([x, up, z]) =>
          seats.every((seat) => Math.hypot(x - seat.x, z - seat.z) > SEAT || up > seat.y + brushed(seat)),
        ),
      )
      if (at.length > 0) blocked.set(`(${a.x}, ${a.y}, ${a.z}) to (${b.x}, ${b.y}, ${b.z})`, at)
    }
  }
  return Object.fromEntries(blocked)
}

test.each(PLACES)("penguins at the %s walk round its own model, not through it", (type) =>
  expect(throughItsModel(type)).toEqual({}),
)

test.each(["petGate", "schoolGate", "villageGate"] as const)("penguins fit through the %s", (type) => {
  const model = standingPoints(type)
  // As far off its middle as the tiles they walk along may be: GATE_ROOM in src/sim/town.ts.
  const aside = (catalogEntry(type).gap! * sizeOn(type)) / 2 - 0.34
  for (const x of [-aside, 0, aside])
    expect(inTheWay(model, { x, y: 0, z: 1 }, { x, y: 0, z: -1 }, SCUFF), `${x} to the right`).toEqual([])
})

/** The steps at which a penguin is hidden at something. */
const hiddenIn = (type: ThingType) =>
  doingAt(atTheMiddle(type)).flatMap(({ steps }) => steps.filter(({ stay }) => stay?.hidden))

test("whoever is hidden is out of sight: deep in the cave, or under the ground", () => {
  expect(THING_TYPES.filter((type) => hiddenIn(type).length > 0).toSorted()).toEqual(["forestCave", "manhole"])
  const front = (catalogEntry("forestCave").depth * sizeOn("forestCave")) / 2
  for (const { z } of hiddenIn("forestCave")) expect(z).toBeLessThan(front - 1.5)
  for (const { y } of hiddenIn("manhole")) expect(y).toBeLessThan(-0.46) // as deep as a penguin is tall
})

/** Where a thrown snowball comes down. */
const landing = ({ x, z, stay }: Step) => ({
  x: x + Math.sin(stay!.heading) * stay!.aim!,
  z: z + Math.cos(stay!.heading) * stay!.aim!,
})

test.each([
  ["snowForts", 4],
  ["sledMountain", 2],
] as const)("at the %s, penguins throw snowballs at each other", (type, pairs) => {
  const throws = doingAt({ ...atTheMiddle(type), turn: 30 }).flatMap(({ steps }) =>
    steps.filter(({ stay }) => stay?.pose === "throw"),
  )
  const hitsAnother = throws.filter((thrower) =>
    throws.some(
      (other) => other !== thrower && Math.hypot(landing(thrower).x - other.x, landing(thrower).z - other.z) < 0.01,
    ),
  )
  for (const { x, z, y, stay } of hitsAnother) {
    const hit = throws.find(
      (other) => Math.hypot(landing({ x, y, z, stay }).x - other.x, landing({ x, y, z, stay }).z - other.z) < 0.01,
    )!
    const up = y + stay!.aimUp! - hit.y
    expect(up, "how high it hits").toBeGreaterThan(0.15)
    expect(up, "how high it hits").toBeLessThan(0.35) // a penguin is 0.46 high
  }
  expect(hitsAnother.length).toBeGreaterThanOrEqual(pairs)
})

const SIZE = 8
/** Open snow, with a place on the tiles from 5,5 on. */
const appeal = (x: number, z: number) => (x < 0 || z < 0 || x >= SIZE || z >= SIZE || (x >= 5 && z >= 5) ? 0 : 1)
const DOOR = { x: 4, z: 5 }

/**
 * Something to do at the place: pet a pet for two seconds on a spot, and leave through the door, if there is one.
 * Penguins never pet anything while strolling, so petting shows they are out at a place.
 */
function visit(name: string, door?: { x: number; z: number }, pets = false): Hangout {
  const spot: Step = { x: 6.5, y: 0.2, z: 6.5, stay: { pose: "pet", seconds: 2, heading: 0 } }
  return { key: name, door, steps: [{ x: 5.5, y: 0, z: 5.5 }, spot, ...(door ? [{ ...door, y: 0 }] : [])], pets }
}

const onItsWay = ({ outing }: Walker) => outing?.step === -1

/** Moves the penguins on until something happens, failing if it never does. */
function advanceUntil(walkers: Walkers, happened: () => boolean, what: string) {
  for (let i = 0; i < 100_000; i++) {
    if (happened()) return
    walkers.advance(0.1)
  }
  throw new Error(`It never happened that ${what}`)
}

/** One penguin, started out busy at the place, as a new one is when luck has it. */
function busyAtPlace(walkers: Walkers, hangout: Hangout): Walker {
  vi.spyOn(Math, "random").mockReturnValue(0.3)
  walkers.settle(1, [hangout])
  seedChance()
  const [walker] = walkers.all
  expect(walker!.outing).toEqual({ hangout, step: 1 })
  return walker!
}

test("penguins walk to a place, do what is planned there, and come back out through its door", () => {
  const walkers = new Walkers(SIZE, appeal)
  walkers.settle(6, [visit("a", DOOR), visit("b", DOOR)])
  const cameIn = new Set<Walker>()
  const cameInFrom: string[] = []
  const cameOutOn: string[] = []
  let petted = false
  for (let i = 0; i < 20_000 && !(cameOutOn.length > 0 && petted); i++) {
    const before = walkers.all.map((walker) => ({ walker, step: walker.outing?.step }))
    walkers.advance(0.1)
    const busy = walkers.all.map(({ outing }) => outing?.hangout).filter(Boolean)
    expect(new Set(busy).size).toBe(busy.length) // one penguin at a time for each
    for (const { walker, step } of before) {
      if (step === -1 && walker.outing?.step === 0) {
        cameInFrom.push(`${walker.fromX},${walker.fromZ}`)
        cameIn.add(walker)
      }
      petted ||= cameIn.has(walker) && walker.rest?.pose === "pet"
      if (cameIn.has(walker) && step === 2 && !walker.outing) cameOutOn.push(`${walker.toX},${walker.toZ}`)
    }
  }
  expect(petted).toBe(true)
  expect(cameOutOn.length).toBeGreaterThan(0)
  expect(new Set([...cameInFrom, ...cameOutOn])).toEqual(new Set([`${DOOR.x},${DOOR.z}`]))
})

test("only a few penguins at a time are on their way to one place", () => {
  const walkers = new Walkers(SIZE, appeal)
  walkers.settle(
    20,
    Array.from({ length: 8 }, (_, k) => visit(`${k}`, DOOR)),
  )
  let most = 0
  for (let i = 0; i < 20_000; i++) {
    walkers.advance(0.1)
    most = Math.max(most, walkers.all.filter(onItsWay).length)
  }
  expect(most).toBe(CROWD)
})

test("penguins only set off for places nearby", () => {
  const size = 40
  const walkers = new Walkers(size, (x, z) => (x >= 0 && z >= 0 && x < size && z < size ? 1 : 0))
  walkers.settle(
    40,
    Array.from({ length: 6 }, (_, k) => visit(`${k}`, { x: 0, z: 0 })),
  )
  const trips: number[] = []
  for (let i = 0; i < 20_000; i++) {
    const before = walkers.all.map(onItsWay)
    walkers.advance(0.1)
    // On open snow, the number of steps to the door in the corner is x + z.
    for (const [k, walker] of walkers.all.entries())
      if (!before[k] && onItsWay(walker)) trips.push(walker.fromX + walker.fromZ)
  }
  expect(trips.length).toBeGreaterThan(10)
  expect(Math.max(...trips)).toBeLessThanOrEqual(LONGEST_TRIP)
})

test("a penguin leaving a place waits while another penguin stands in the doorway", () => {
  const walkers = new Walkers(SIZE, appeal)
  const leaving = busyAtPlace(walkers, visit("a", DOOR))
  const sitter: Walker = { ...leaving, fromX: DOOR.x, fromZ: DOOR.z, fromY: 0, toX: DOOR.x, toZ: DOOR.z, toY: 0 }
  sitter.outing = undefined
  sitter.rest = { pose: "sit", time: 0, seconds: Infinity, distance: 0 }
  walkers.all.push(sitter)
  for (let i = 0; i < 100; i++) walkers.advance(0.1) // long after it has done petting
  expect(leaving.outing?.step).toBe(1)
  expect(leaving.rest?.pose).toBe("stand")
  sitter.rest!.seconds = 0
  advanceUntil(walkers, () => !leaving.outing, "the penguin came out")
  expect([leaving.toX, leaving.toZ]).toEqual([DOOR.x, DOOR.z])
})

test("a place is entered from its first door that is free, and left out when none is", () => {
  const park = atTheMiddle("skatePark")
  const doorWhen = (isOpen: (x: number, z: number) => boolean) => hangoutsAt([park], straightFrom(isOpen))[0]?.door
  // Its doors, in the order it lists them, are in front of the stairs to the deck, half a tile and then one and a half
  // to the right of its middle.
  expect(doorWhen((x, z) => z === 4 && x === 0)).toEqual({ x: 0, z: 4 })
  expect(doorWhen((x, z) => z === 4 && x === 2)).toEqual({ x: 2, z: 4 })
  expect(doorWhen((x, z) => z === 4 && (x === 0 || x === 2))).toEqual({ x: 0, z: 4 })
  expect(doorWhen(() => false)).toBeUndefined()
})

test("penguins at a place that can't be walked to stay there, and keep doing what is planned", () => {
  const walkers = new Walkers(SIZE, appeal)
  walkers.settle(3, [visit("iceberg")])
  const stranded = walkers.all.find(({ outing }) => outing)
  expect(stranded).toBeDefined()
  let pets = 0
  for (let i = 0; i < 1000; i++) {
    const wasPetting = stranded!.rest?.pose === "pet"
    walkers.advance(0.1)
    if (!wasPetting && stranded!.rest?.pose === "pet") pets++
    expect(stranded!.outing).toBeDefined()
  }
  expect(pets).toBeGreaterThan(5)
})

/** One penguin strolling on the snow with a pet of its own, and what there is to do. */
function withPet(hangouts: Hangout[]) {
  vi.spyOn(Math, "random").mockReturnValue(0.01) // it has a pet
  const alone = new Walkers(SIZE, appeal)
  alone.settle(1)
  seedChance()
  const walkers = new Walkers(SIZE, appeal)
  walkers.settle(0, hangouts)
  const [owner] = alone.all as [Walker]
  expect(owner.pet).toBeDefined()
  walkers.all.push(owner)
  return { walkers, owner }
}

test("a penguin walking its pet only goes where pets are welcome", () => {
  const { walkers, owner } = withPet([visit("pets", DOOR, true), visit("no pets", DOOR)])
  const places = new Set<string>()
  for (let round = 0; round < 40; round++) {
    advanceUntil(walkers, () => owner.outing !== undefined, "the penguin set off")
    places.add(owner.outing!.hangout.key)
    owner.outing = undefined
  }
  expect([...places]).toEqual(["pets"])
})

test("a penguin walking its pet turns round to play with it, and leads it on from there", () => {
  const { walkers, owner } = withPet([visit("pets", DOOR, true)])
  advanceUntil(walkers, () => owner.rest?.pose === "pet", "the penguin played with its pet")
  for (let i = 0; i < 10; i++) walkers.advance(0.1)
  const { x, z, heading } = owner.pet!
  const [dx, dz] = [x - owner.fromX, z - owner.fromZ]
  expect(Math.hypot(dx, dz)).toBeCloseTo(PET_DISTANCE, 1)
  expect(owner.heading).toBeCloseTo(Math.atan2(dx, dz), 5)
  expect(Math.cos(heading - Math.atan2(-dx, -dz))).toBeCloseTo(1, 5) // facing the penguin
  advanceUntil(walkers, () => owner.rest === undefined && owner.progress > 0, "the penguin walked on")
  const pet = owner.pet!
  const distance = Math.hypot(
    pet.x - (owner.fromX + (owner.toX - owner.fromX) * owner.progress),
    pet.z - (owner.fromZ + (owner.toZ - owner.fromZ) * owner.progress),
  )
  expect(distance).toBeLessThanOrEqual(PET_DISTANCE + 1e-9) // led on its leash, not left behind
})

test("two penguins that are done at once by the same door both get away from it", () => {
  const walkers = new Walkers(SIZE, appeal)
  // Each stands closer to the door than penguins strolling by would come to them, as at the volleyball net.
  const near = (key: string, x: number): Hangout => {
    const { door, steps } = visit(key, DOOR)
    return { key, door, pets: false, steps: [{ ...steps[1]!, x, y: 0, z: DOOR.z + 0.4 }, ...steps.slice(2)] }
  }
  const [left, right] = [near("left", DOOR.x - 0.1), near("right", DOOR.x + 0.1)]
  vi.spyOn(Math, "random").mockReturnValue(0.3) // both start out there
  walkers.settle(2, [left, right])
  seedChance()
  expect(walkers.all.map(({ outing }) => outing?.hangout.key).toSorted()).toEqual(["left", "right"])
  const gone = new Set<Walker>()
  for (let i = 0; i < 200; i++) {
    walkers.advance(0.1)
    for (const walker of walkers.all) if (!walker.outing) gone.add(walker)
  }
  expect(gone.size).toBe(2)
})

test("the first time up Sled Mountain a penguin does something at the top, and then it slides down twice", () => {
  const visits = doingAt(atTheMiddle("sledMountain"))
  const atTheTop = visits.map(({ steps }) =>
    steps.flatMap(({ y, stay, gear }) =>
      stay && y > 3.8 * sizeOn("sledMountain") && gear !== "tube" ? [stay.pose] : [],
    ),
  )
  expect(atTheTop).toEqual([["sit"], ["throw"], ["throw"]])
  for (const { steps } of visits) expect(steps.filter(({ stay, gear }) => stay && gear === "tube")).toHaveLength(2)
})
