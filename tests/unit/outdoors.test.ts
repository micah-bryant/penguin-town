import { expect, test, vi } from "vitest"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { CLASSIC_LAYOUT } from "../../src/sim/classicLayout"
import { footprint, isLand, type Rotation } from "../../src/sim/grid"
import { type Hangout, hangoutsAt, type Step } from "../../src/sim/outdoors"
import { Island } from "../../src/sim/state"
import { Walkers } from "../../src/sim/walkers"

const PLACES = ["snowForts", "skatePark", "cove", "petPark", "iceRink", "sledMountain"] as const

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
  for (const type of PLACES) expect(hangouts.filter(({ key }) => key.startsWith(`${type}@`)).length).toBeGreaterThan(2)
  const onIceberg = hangouts.filter(({ key }) => key.startsWith("iceberg@"))
  expect(onIceberg.map(({ door }) => door)).toEqual([undefined, undefined, undefined])
  for (const { door, steps } of hangouts.filter((hangout) => !onIceberg.includes(hangout))) {
    expect(openOn(island)(door!.x, door!.z)).toBe(true)
    expect(steps.at(-1)).toMatchObject({ x: door!.x, y: 0, z: door!.z }) // back out where it came in
  }
})

test("whichever way a place is turned, penguins come in next to it and keep to it until they leave", () => {
  for (const type of OBJECT_TYPES.filter((each) => catalogEntry(each).kind !== "decoration")) {
    for (const rotation of [0, 1, 2, 3] as Rotation[]) {
      const object = { id: 1, type, x: 10, z: 10, rotation }
      const { width, depth } = footprint(type, rotation)
      const isOn = ({ x, z }: { x: number; z: number }) => x > 9.4 && x < 9.6 + width && z > 9.4 && z < 9.6 + depth
      for (const { door, steps } of hangoutsAt([object], (x, z) => !isOn({ x, z }))) {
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

/** Something to do at the place: dance for two seconds on a spot, and leave through the door, if there is one. */
function dance(name: string, door?: { x: number; z: number }, pets = false): Hangout {
  const spot: Step = { x: 6.5, y: 0.2, z: 6.5, stay: { pose: "dance", seconds: 2, heading: 0 } }
  return { key: name, door, steps: [{ x: 5.5, y: 0, z: 5.5 }, spot, ...(door ? [{ ...door, y: 0 }] : [])], pets }
}

test("penguins walk to a place, do what is planned there, and come back out through its door", () => {
  const walkers = new Walkers(SIZE, appeal)
  const door = { x: 4, z: 5 }
  walkers.settle(6, [dance("a", door), dance("b", door)])
  const wentInFrom: string[] = []
  const cameOutOn: string[] = []
  let danced = false
  for (let i = 0; i < 20_000 && !(wentInFrom.length && cameOutOn.length && danced); i++) {
    const before = walkers.all.map((walker) => ({ walker, step: walker.outing?.step }))
    walkers.advance(0.1)
    const busy = walkers.all.map(({ outing }) => outing?.hangout).filter(Boolean)
    expect(new Set(busy).size).toBe(busy.length) // one penguin at a time for each
    for (const { walker, step } of before) {
      danced ||= walker.rest?.pose === "dance"
      if (step === -1 && walker.outing?.step === 0) wentInFrom.push(`${walker.fromX},${walker.fromZ}`)
      if (step === 2 && !walker.outing) cameOutOn.push(`${walker.toX},${walker.toZ}`)
    }
  }
  expect(danced).toBe(true)
  expect(wentInFrom.length).toBeGreaterThan(0)
  expect(cameOutOn.length).toBeGreaterThan(0)
  expect(new Set([...wentInFrom, ...cameOutOn])).toEqual(new Set(["4,5"]))
})

test("penguins at a place that can't be walked to stay there, and keep doing what is planned", () => {
  const walkers = new Walkers(SIZE, appeal)
  walkers.settle(3, [dance("iceberg")])
  const stranded = walkers.all.find(({ outing }) => outing)
  expect(stranded).toBeDefined()
  let dances = 0
  for (let i = 0; i < 1000; i++) {
    const wasDancing = stranded!.rest?.pose === "dance"
    walkers.advance(0.1)
    if (!wasDancing && stranded!.rest?.pose === "dance") dances++
    expect(stranded!.outing).toBeDefined()
  }
  expect(dances).toBeGreaterThan(5)
})

test("when a place is taken away, the penguins out there come back to the snow", () => {
  const walkers = new Walkers(SIZE, appeal)
  walkers.settle(3, [dance("iceberg")])
  expect(walkers.all.some(({ outing }) => outing)).toBe(true)
  walkers.settle(3, [])
  expect(walkers.all).toHaveLength(3)
  for (const { outing, toX, toZ } of walkers.all) {
    expect(outing).toBeUndefined()
    expect(appeal(toX, toZ)).toBe(1)
  }
})

test("a penguin walking its pet only goes where pets are welcome", () => {
  const walkers = new Walkers(SIZE, appeal)
  const luck = vi.spyOn(Math, "random").mockReturnValue(0.01) // has a pet, and starts out on the snow
  walkers.settle(1)
  luck.mockRestore()
  const [owner] = walkers.all
  const door = { x: 4, z: 5 }
  const places = new Set<string>()
  for (let round = 0; round < 40; round++) {
    walkers.settle(1, [dance("pets", door, true), dance("no pets", door)])
    while (!owner!.outing) walkers.advance(0.1)
    places.add(owner!.outing.hangout.key)
    owner!.outing = undefined
  }
  expect([...places]).toEqual(["pets"])
})

test("a penguin on its way to a place gives up when the way there is built over", () => {
  const walls = new Set<string>()
  const walkers = new Walkers(SIZE, (x, z) => (walls.has(`${x},${z}`) ? 0 : appeal(x, z)))
  const door = { x: 4, z: 5 }
  walkers.settle(1, [dance("a", door)])
  const [walker] = walkers.all
  const onDoor = ({ x, z }: { x: number; z: number }) => x === door.x && z === door.z
  while (
    walker!.outing?.step !== -1 ||
    onDoor({ x: walker!.fromX, z: walker!.fromZ }) ||
    onDoor({ x: walker!.toX, z: walker!.toZ })
  )
    walkers.advance(0.1)
  walls.add(`${door.x},${door.z}`)
  walkers.settle(1, [dance("a", door)])
  for (let i = 0; i < 100 && walker!.outing; i++) walkers.advance(0.1)
  expect(walkers.all).toEqual([walker])
  expect(walker!.outing).toBeUndefined()
})
