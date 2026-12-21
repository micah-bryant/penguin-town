import { expect, test, vi } from "vitest"
import { catalogEntry, OBJECT_TYPES, type ObjectType } from "../../src/sim/catalog"
import { CLASSIC_LAYOUT } from "../../src/sim/classicLayout"
import { footprint, GRID_SIZE, isLand, type Rotation, spotsThatSuit } from "../../src/sim/grid"
import { type Hangout, hangoutsAt, type Step } from "../../src/sim/outdoors"
import { Island } from "../../src/sim/state"
import { CROWD, LONGEST_TRIP, PET_DISTANCE, PLAY_DISTANCE, type Walker, Walkers } from "../../src/sim/walkers"
import { edgePointsOf } from "./glb"
import {
  alongTheRide,
  alongTheWay,
  atTheMiddle,
  riding,
  hangoutsByEveryWay,
  pathOf,
  shown,
  STEP,
  waysInto,
} from "./walks"

/** Every outdoor place, and the buildings that are outdoor spots too. */
const PLACES = [...OBJECT_TYPES.filter((type) => catalogEntry(type).kind === "place"), "iceRink", "sledMountain"]

function classicIsland() {
  const island = new Island()
  island.load(CLASSIC_LAYOUT)
  return island
}

/** Free land, as penguins see it. */
const openOn = (island: Island) => (x: number, z: number) => isLand(x, z) && !island.objectAt(x, z)

test("in the classic layout, penguins can walk to every outdoor place, and the iceberg has penguins that stay", () => {
  const island = classicIsland()
  const hangouts = hangoutsAt(island.objects, openOn(island))
  const at = (type: string) => hangouts.filter(({ key }) => key.startsWith(`${type}@`))
  for (const type of PLACES) expect(at(type).length, type).toBeGreaterThan(2)
  const onIceberg = at("iceberg")
  expect(onIceberg.map(({ door }) => door)).toEqual(onIceberg.map(() => undefined))
  for (const { door, steps } of hangouts.filter((hangout) => !onIceberg.includes(hangout))) {
    expect(openOn(island)(door!.x, door!.z)).toBe(true)
    expect(steps.at(-1)).toMatchObject({ x: door!.x, y: 0, z: door!.z }) // back out where it came in
  }

  const walkers = new Walkers(GRID_SIZE, (x, z) => Number(openOn(island)(x, z)))
  walkers.settle(60, hangouts)
  const stranded = walkers.all.filter(({ outing }) => outing && onIceberg.includes(outing.hangout))
  expect(stranded).toHaveLength(onIceberg.length)
  for (let i = 0; i < 3000; i++) walkers.advance(0.1)
  for (const walker of stranded) {
    expect(walkers.all).toContain(walker)
    expect(onIceberg).toContain(walker.outing?.hangout)
  }
})

test("whichever way a place is turned, penguins come in next to it and keep to it until they leave", () => {
  for (const type of OBJECT_TYPES.filter((each) => catalogEntry(each).kind !== "decoration")) {
    for (const rotation of [0, 1, 2, 3] as Rotation[]) {
      const object = { id: 1, type, x: 10, z: 10, rotation }
      const { width, depth } = footprint(type, rotation)
      const isOn = ({ x, z }: { x: number; z: number }) => x > 9.4 && x < 9.6 + width && z > 9.4 && z < 9.6 + depth
      const doors = waysInto(object)
      const tiles = new Set(doors.map(({ x, z }) => `${x},${z}`))
      expect(tiles.size, `${type} turned ${rotation}: two ways share a tile`).toBe(doors.length)
      for (const door of doors) expect(isOn(door), `${type} turned ${rotation}`).toBe(false)
      const hangouts = hangoutsByEveryWay(object)
      for (const { door, steps } of hangouts) {
        if (!door) continue
        const sides = [
          [1, 0],
          [-1, 0],
          [0, 1],
          [0, -1],
        ]
        expect(sides.some(([dx, dz]) => isOn({ x: door.x + dx!, z: door.z + dz! }))).toBe(true)
        for (const step of steps.slice(0, -1)) expect(isOn(step), `${type} turned ${rotation}`).toBe(true)
      }
    }
  }
})

test.each(OBJECT_TYPES.filter((type) => catalogEntry(type).at === "shore"))(
  "wherever the %s fits on the shore, penguins come in to it from the land",
  (type) => {
    const spots = spotsThatSuit(type)
    expect(spots.length).toBeGreaterThan(10)
    for (const spot of spots) {
      const island = new Island()
      island.place(type, spot)
      const hangouts = hangoutsAt(island.objects, openOn(island))
      expect(hangouts.length, JSON.stringify(spot)).toBeGreaterThan(2)
      for (const { door } of hangouts) expect(isLand(door!.x, door!.z)).toBe(true)
    }
  },
)

/** How far above its feet a penguin may brush its own model, such as the boat's cushions it steps over or a bank of
 * snow. */
const SCUFF = 0.05
/**
 * A penguin climbs onto a seat and off it. On those steps, anything within this distance of the seat (seen from above)
 * and no higher than the seat plus SCUFF is let through.
 */
const SEAT = 0.2

/** Every step a penguin takes at a place that goes through its model, with a few of the points it goes through. */
function throughItsModel(type: ObjectType) {
  const model = edgePointsOf(type, STEP)
  const blocked = new Map<string, number[][]>()
  const checked = new Set<string>() // rides go to and fro along the same legs many times
  for (const hangout of hangoutsByEveryWay(atTheMiddle(type))) {
    const path = pathOf(hangout)
    for (const [i, a] of path.slice(0, -1).entries()) {
      const b = path[i + 1]!
      const leg = JSON.stringify([a, b])
      if (checked.has(leg)) continue
      checked.add(leg)
      const seats = [a, b].filter(({ stay }) => stay?.pose === "sit")
      const inside = riding(b) ? alongTheRide(model, a, b, SCUFF) : alongTheWay(model, a, b, SCUFF)
      const at = shown(
        inside.filter(([x, up, z]) =>
          seats.every((seat) => Math.hypot(x - seat.x, z - seat.z) > SEAT || up > seat.y + SCUFF),
        ),
      )
      if (at.length > 0) blocked.set(`(${a.x}, ${a.y}, ${a.z}) to (${b.x}, ${b.y}, ${b.z})`, at)
    }
  }
  return Object.fromEntries(blocked)
}

test.each(OBJECT_TYPES.filter((type) => hangoutsByEveryWay(atTheMiddle(type)).length > 0))(
  "penguins at the %s walk round its own model, not through it",
  (type) => expect(throughItsModel(type)).toEqual({}),
)

/** Where a thrown snowball comes down. */
const landing = ({ x, z, stay }: Step) => ({
  x: x + Math.sin(stay!.heading) * stay!.aim!,
  z: z + Math.cos(stay!.heading) * stay!.aim!,
})

test("at the Snow Forts, the two forts throw snowballs at each other", () => {
  const island = new Island()
  island.place("snowForts", { x: 20, z: 20, rotation: 3 })
  const throws = hangoutsAt(island.objects, openOn(island)).flatMap(({ steps }) =>
    steps.filter(({ stay }) => stay?.pose === "throw"),
  )
  const hitsAnother = throws.filter((thrower) =>
    throws.some(
      (other) => other !== thrower && Math.hypot(landing(thrower).x - other.x, landing(thrower).z - other.z) < 0.01,
    ),
  )
  expect(hitsAnother.length).toBeGreaterThanOrEqual(4)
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
  const luck = vi.spyOn(Math, "random").mockReturnValue(0.3)
  walkers.settle(1, [hangout])
  luck.mockRestore()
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
  const park = { id: 1, type: "skatePark", x: 10, z: 10, rotation: 0 } as const
  // The Skate Park's doors, in the order it lists them: in front of the stairs to the deck, then to their right.
  const [first, second] = ["12,14", "13,14"]
  const doorsWhen = (isOpen: (x: number, z: number) => boolean) =>
    new Set(hangoutsAt([park], isOpen).map(({ door }) => `${door!.x},${door!.z}`))
  expect(doorsWhen(() => true)).toEqual(new Set([first]))
  expect(doorsWhen((x, z) => `${x},${z}` !== first)).toEqual(new Set([second]))
  expect(hangoutsAt([park], (x, z) => ![first, second].includes(`${x},${z}`))).toEqual([])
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

test("penguins out at a place that still stands carry on when the island changes elsewhere", () => {
  const walkers = new Walkers(SIZE, appeal)
  const busy = busyAtPlace(walkers, visit("a", DOOR))
  const { toX, toZ, rest } = busy
  const same = visit("a", DOOR) // made again, as each change of the island does
  walkers.settle(1, [same])
  expect(walkers.all).toHaveLength(1)
  expect(walkers.all[0]).toBe(busy)
  expect(busy.outing?.hangout).toBe(same)
  expect(busy.outing?.step).toBe(1)
  expect([busy.toX, busy.toZ, busy.rest]).toEqual([toX, toZ, rest])
})

test("when a place is taken away, the penguins out there come back to the snow", () => {
  const walkers = new Walkers(SIZE, appeal)
  walkers.settle(3, [visit("iceberg")])
  expect(walkers.all.some(({ outing }) => outing)).toBe(true)
  walkers.settle(3, [])
  expect(walkers.all).toHaveLength(3)
  for (const { outing, toX, toZ } of walkers.all) {
    expect(outing).toBeUndefined()
    expect(appeal(toX, toZ)).toBe(1)
  }
})

test("when a place is taken away, a penguin on its way there strolls on", () => {
  const walkers = new Walkers(SIZE, appeal)
  // Pets are welcome, so that it sets off even if it has one.
  const place = visit("a", DOOR, true)
  walkers.settle(1, [place])
  const [walker] = walkers.all
  advanceUntil(walkers, () => onItsWay(walker!), "the penguin set off")
  walkers.settle(1, [])
  expect(walkers.all).toHaveLength(1)
  expect(walkers.all[0]).toBe(walker)
  expect(walker!.outing).toBeUndefined()
  const tiles = new Set<string>()
  advanceUntil(walkers, () => tiles.add(`${walker!.toX},${walker!.toZ}`).size > 3, "the penguin walked on")
  expect(walkers.all[0]).toBe(walker)
  expect(walker!.outing).toBeUndefined()
})

test("a penguin walking its pet only goes where pets are welcome", () => {
  const walkers = new Walkers(SIZE, appeal)
  const luck = vi.spyOn(Math, "random").mockReturnValue(0.01) // has a pet, and starts out on the snow
  walkers.settle(1)
  luck.mockRestore()
  const [owner] = walkers.all
  expect(owner!.pet).toBeDefined()
  const places = new Set<string>()
  for (let round = 0; round < 40; round++) {
    walkers.settle(1, [visit("pets", DOOR, true), visit("no pets", DOOR)])
    advanceUntil(walkers, () => owner!.outing !== undefined, "the penguin set off")
    places.add(owner!.outing!.hangout.key)
    owner!.outing = undefined
  }
  expect([...places]).toEqual(["pets"])
})

test("a penguin walking its pet plays with that pet in front of it, and leads it on from there", () => {
  const walkers = new Walkers(SIZE, appeal)
  const luck = vi.spyOn(Math, "random").mockReturnValue(0.01) // has a pet, and starts out on the snow
  walkers.settle(1)
  luck.mockRestore()
  const [owner] = walkers.all
  walkers.settle(1, [visit("pets", DOOR, true)])
  advanceUntil(walkers, () => owner!.rest?.pose === "pet", "the penguin played with its pet")
  const { x, z, heading } = owner!.pet!
  expect(x - owner!.fromX).toBeCloseTo(0, 5) // the spot faces along z, so the pet is straight in front
  expect(z - owner!.fromZ).toBeCloseTo(PLAY_DISTANCE, 5)
  expect(heading).toBeCloseTo(Math.PI, 5) // facing the penguin
  advanceUntil(walkers, () => owner!.rest === undefined && owner!.progress > 0, "the penguin walked on")
  const pet = owner!.pet!
  const distance = Math.hypot(
    pet.x - (owner!.fromX + (owner!.toX - owner!.fromX) * owner!.progress),
    pet.z - (owner!.fromZ + (owner!.toZ - owner!.fromZ) * owner!.progress),
  )
  expect(distance).toBeLessThanOrEqual(PET_DISTANCE + 1e-9) // led on its leash, not left behind
})

test("a penguin on its way to a place gives up when the way there is built over", () => {
  const walls = new Set<string>()
  const walkers = new Walkers(SIZE, (x, z) => (walls.has(`${x},${z}`) ? 0 : appeal(x, z)))
  // Pets are welcome, so that it sets off even if it has one.
  const place = visit("a", DOOR, true)
  walkers.settle(1, [place])
  const [walker] = walkers.all
  const onDoor = (x: number, z: number) => x === DOOR.x && z === DOOR.z
  const awayFromDoor = () => !onDoor(walker!.fromX, walker!.fromZ) && !onDoor(walker!.toX, walker!.toZ)
  advanceUntil(walkers, () => onItsWay(walker!) && awayFromDoor(), "the penguin set off, away from the door")
  walls.add(`${DOOR.x},${DOOR.z}`)
  walkers.settle(1, [visit("a", DOOR, true)])
  for (let i = 0; i < 100 && walker!.outing; i++) walkers.advance(0.1)
  expect(walkers.all).toHaveLength(1)
  expect(walkers.all[0]).toBe(walker)
  expect(walker!.outing).toBeUndefined()
})
