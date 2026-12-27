import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { MOST_PENGUINS, MOST_PETS } from "../../src/inside"
import { type Limb, loadRoom, type Pieces, setLamp } from "../../src/render/assets"
import { CrowdLayer } from "../../src/render/crowd"
import { addRoomParts, AT_TELEPHONES, movePieces } from "../../src/render/roomParts"
import { PropLayer, SLICES } from "../../src/render/props"
import { ahead as inFrontOf, currentStep, type Walker } from "../../src/sim/cast"
import type { Point3, Step } from "../../src/sim/plan"
import { addCups, addDrumsticks, addHeld, Bits, OPPONENT } from "../../src/render/held"
import { dueling, fitting, POSES, snowballAt, SPRINT, STANDING, wiping } from "../../src/render/poses"
import {
  BLEND,
  BREW,
  CALL,
  CAN,
  DRESSING,
  DUEL,
  HONOR,
  HOOPS,
  LID,
  RACE,
  REACH,
  STORY,
  THROW,
  TURNS,
  TYPING,
} from "../../src/sim/pose"
import { PRINTS } from "../../src/sim/press"
import { addTrick } from "../../src/render/tricks"
import { type Pet, PET_COLORS } from "../../src/sim/pets"
import { type Activity, activityEntry, type RoomName, ROOMS } from "../../src/sim/rooms"
import { APPLAUSE, AWAY, type RoomPlan, SONG, Visitors } from "../../src/sim/visitors"
import { nearest as nearestOf } from "../../src/sim/ways"
import { ESCALATOR, stepsAt } from "../../src/sim/escalator"
import { doorAt } from "../../src/sim/fishing"
import { BOARD, discsAt, GAMES_PLAYED, WON } from "../../src/sim/fourInARow"
import { basketballAt, HOOP } from "../../src/sim/hoops"
import { LESSON } from "../../src/sim/lessons"
import { CART } from "../../src/sim/mineCart"
import { BAR, HEIGHTS } from "../../src/sim/limbo"
import { aimOf, scoreOf, TARGETS, timeLeft } from "../../src/sim/lounge"
import { notesOf } from "../../src/sim/office"
import { actorAt, curtainAt, PLAY, playAt } from "../../src/sim/play"
import { OUTFITS, TURN } from "../../src/sim/show"
import { edgePointsOf, loadFromDisk, type Point, solidsOf, surfaceOf, trianglesOf } from "./glb"
import { seedChance } from "./luck"
import { drawn, model } from "./stage"
import { dist, named, stretchesIn } from "./walks"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false })) // which reads the page's address

// What goes on in the rooms as they are, with the places their models mark, and what is drawn of it.

beforeEach(() => {
  seedChance()
  loadFromDisk()
})
afterEach(() => void vi.restoreAllMocks())

const STEP = 0.1

/** Goes on for some seconds, with something to look at after each step. */
function watch(visitors: Visitors, seconds: number, look: () => void) {
  for (let time = 0; time < seconds; time += STEP) {
    visitors.advance(STEP)
    look()
  }
}

const isStaff = ({ outing }: Walker) => {
  const activity = outing!.hangout.key.split(" ")[0]
  return activity !== AWAY && activityEntry(activity as Activity).seconds === Infinity
}

const isAway = ({ rest, outing }: Walker) => rest !== undefined && outing!.hangout.key === AWAY

test.each(Object.keys(ROOMS) as RoomName[])("the %s has places for as many guests as it says", async (name) => {
  const { plan } = await loadRoom(name)
  const visitors = new Visitors(plan, ROOMS[name]!)
  const staff = plan.spots.filter(({ activity }) => activityEntry(activity).seconds === Infinity).length
  const [least, most] = ROOMS[name]!.headcount
  expect(least).toBeLessThan(most) // so that they can come and go
  // There is room to draw them all, each with a pet.
  expect(most + staff).toBeLessThanOrEqual(MOST_PENGUINS)
  expect(most + plan.pets.length).toBeLessThanOrEqual(MOST_PETS)
  const counts: number[] = []
  watch(visitors, 300, () => counts.push(visitors.all.filter((walker) => !isAway(walker)).length - staff))
  expect(Math.max(...counts)).toBeLessThanOrEqual(most)
  expect(counts.filter((count) => count < least).length / counts.length).toBeLessThan(0.08)
})

/** A layer to draw a room's penguins with, in which pets are boxes and every other model is an empty shape. With
 * Santa's suit, somebody can be Santa. */
function layer(hasSuit = false) {
  const box = {
    geometry: new THREE.BoxGeometry(), // whose sides are its parts
    materials: Array.from({ length: 6 }, () => new THREE.MeshBasicMaterial()),
  }
  const { geometry, materials } = model()
  const body: Limb = { name: "penguin", joint: new THREE.Vector3(), geometry, material: materials[0]! }
  const gear = { pizzaSlice: model(), mug: model(), guitar: model(), tuba: model(), maraca: model(), receiver: model() }
  const crowd = new CrowdLayer(
    hasSuit ? [body, { ...body, name: "santa" }] : [body],
    { ...gear, pet: box, petGrumpy: model(), petToothy: model() },
    { penguins: MOST_PENGUINS, pets: MOST_PETS, bits: 100 },
  )
  const pets = (crowd.group.children as THREE.InstancedMesh[]).find(
    (mesh) => mesh.geometry.index === box.geometry.index,
  )!
  return {
    crowd,
    pets,
    draw(visitors: Visitors) {
      crowd.clear()
      crowd.draw(visitors, STEP)
      crowd.show()
    },
  }
}

test.each(Object.keys(ROOMS) as RoomName[])("whatever goes on in the %s can be drawn", async (name) => {
  const { plan } = await loadRoom(name)
  const visitors = new Visitors(plan, ROOMS[name]!)
  const { draw } = layer()
  expect(() => watch(visitors, 120, () => draw(visitors))).not.toThrow()
})

test("on the Beacon, whoever flies has the jet pack on its back", async () => {
  const visitors = new Visitors((await loadRoom("beacon")).plan, { visits: [["fly"]], headcount: [0, 1] })
  const { crowd, draw } = layer()
  let flown = 0
  watch(visitors, 60, () => {
    draw(visitors)
    const flyer = visitors.all.find(({ rest }) => rest?.pose === "fly")
    if (!flyer) return
    flown += STEP
    const pack = crowd.bits.meshes.flatMap(drawn)
    expect(pack.length).toBeGreaterThan(5)
    for (const { x, z } of pack) expect(Math.hypot(x - flyer.toX, z - flyer.toZ)).toBeLessThan(0.5)
  })
  expect(flown).toBeGreaterThan(10)
})

test("Santa puts nothing on over his suit, but whoever plays the snowman is one, and no Santa", async () => {
  vi.spyOn(Math, "random").mockReturnValue(0) // everybody would be Santa
  const { crowd, draw } = layer(true)
  seedChance()
  const mostWornIn = async (room: "sportShop" | "theater") => {
    const visitors = new Visitors((await loadRoom(room)).plan, ROOMS[room]!)
    let most = 0
    watch(visitors, 60, () => {
      draw(visitors)
      most = Math.max(most, crowd.bits.meshes.flatMap(drawn).length)
    })
    return most
  }
  expect(await mostWornIn("sportShop")).toBe(0)
  expect(await mostWornIn("theater")).toBeGreaterThan(0)
})

/** A long way from the counter by the door to a single place to do something, in a room that is larger than its script made it. */
const single = (activity: Activity): RoomPlan => ({
  aisle: [
    { x: 0, y: 0, z: -8 },
    { x: 0, y: 0, z: 0 },
  ],
  spots: [
    { activity: "order", x: 0.5, y: 0, z: -7.5, heading: 0, scale: 1.5 },
    { activity, x: 1, y: 0, z: 0, heading: 0, scale: 1.5 },
  ],
  pets: [],
})

/** A guest that does one thing, and how to see what is drawn of something on its first visit, seen from the guest. */
function guestAt(activity: Activity) {
  const visitors = new Visitors(single(activity), { visits: [["order", activity]], headcount: [0, 1] })
  const guest = visitors.all[0]!
  const { crowd, draw } = layer()
  const at = { x: 0, y: 0, z: 0 }
  /** What is drawn on the way there, while it is busy and as it leaves, picture by picture. */
  function see(meshes: THREE.InstancedMesh[]) {
    const onItsWay: THREE.Vector3[][] = []
    const busy: THREE.Vector3[][] = []
    const leaving: THREE.Vector3[][] = []
    while (!guest.outing!.hangout.key.startsWith(activity)) visitors.advance(STEP)
    while (!isAway(guest) && busy.length < 1000) {
      draw(visitors)
      visitors.locate(guest, at)
      const seen = meshes.flatMap(drawn).map((point) => point.sub(at as THREE.Vector3))
      if (guest.rest) busy.push(seen)
      else if (busy.length === 0) onItsWay.push(seen)
      else if (activityEntry(activity).takesHome) leaving.push(seen)
      else if (seen.length > 0) throw new Error("it still has it on the way out")
      visitors.advance(STEP)
    }
    leaving.pop() // by then it is out of the door
    return { onItsWay, busy, leaving }
  }
  return { crowd, see }
}

test.each([
  ["guitar", "guitar", 1],
  ["tuba", "tuba", 1],
  ["maracas", "maraca", 2],
] as const)(
  "whoever plays the %s has it all the way there, while playing, and until it has left",
  (activity, prop, count) => {
    const { crowd, see } = guestAt(activity)
    const { onItsWay, busy, leaving } = see([crowd.prop(prop).mesh])
    expect(Math.min(onItsWay.length, leaving.length)).toBeGreaterThan(20)
    expect(busy.length).toBeGreaterThan(200)
    for (const seen of [...onItsWay, ...busy, ...leaving]) {
      expect(seen).toHaveLength(count)
      for (const each of seen) expect(each.length()).toBeLessThan(0.5)
    }
  },
)

test("whoever drums has two sticks all the way there, while playing, and until it has left", () => {
  const { crowd, see } = guestAt("drum")
  const { onItsWay, busy, leaving } = see(crowd.bits.meshes)
  expect(leaving.length).toBeGreaterThan(20)
  for (const seen of [...onItsWay, ...busy, ...leaving]) expect(seen).toHaveLength(2)
})

test("a mug is carried to the table, and is then the one in the drinker's flippers", () => {
  const [{ crowd, see }, other] = [guestAt("drink"), guestAt("drink")]
  const counts = ({ onItsWay, busy }: ReturnType<typeof see>) =>
    // For the first picture it still stands outside the door.
    [onItsWay.slice(1), busy].map((pictures) => new Set(pictures.map(({ length }) => length > 0)))
  expect(counts(see([crowd.prop("mug").mesh]))).toEqual([new Set([true]), new Set([false])])
  expect(counts(other.see(other.crowd.bits.meshes))).toEqual([new Set([false]), new Set([true])])
})

test("a pizza is carried whole, and gets less on the table, which is as far away as the room is large", () => {
  const { crowd, see } = guestAt("eat")
  const { onItsWay, busy } = see([crowd.prop("pizzaSlice").mesh])
  for (const slices of onItsWay) expect(slices).toHaveLength(6)
  const left = busy.map(({ length }) => length)
  expect(left).toEqual(left.toSorted((a, b) => b - a))
  expect([left[0], left.at(-1)]).toEqual([6, 1])
  for (const { x, y, z } of busy.flat()) {
    expect(x).toBeCloseTo(0)
    expect(y).toBeCloseTo(0.17 * 1.5)
    expect(z).toBeCloseTo(0.3 * 1.5)
  }
})

/** The different numbers of pieces in some pictures, in order. */
const countsOf = (pictures: THREE.Vector3[][]) => [...new Set(pictures.map(({ length }) => length))]

test("lunch is carried on a tray, and is then eaten from the flippers", () => {
  const { crowd, see } = guestAt("lunch")
  const { onItsWay, busy } = see(crowd.bits.meshes)
  expect(countsOf(onItsWay.slice(1))).toEqual([7]) // the tray, two for the drink and four for the burger
  expect(countsOf(busy)).toEqual([7])
  const highest = ({ length }: THREE.Vector3[], i: number) => Math.max(...busy[i]!.slice(0, length).map(({ y }) => y))
  expect(Math.max(...busy.map(highest))).toBeGreaterThan(0.3) // up at its beak
})

/** How what a guest carries stands around it, on the way and once it has settled down, and how high the highest piece is. */
function carrying(activity: "parcels" | "balloon") {
  const visitors = new Visitors(single(activity), { visits: [["order", activity]], headcount: [0, 1] })
  const guest = visitors.all[0]!
  const { crowd, draw } = layer()
  const at = { x: 0, y: 0, z: 0 }
  const seen = { way: new Set<string>(), rest: new Set<string>(), highest: 0 }
  watch(visitors, 60, () => {
    if (!guest.outing!.hangout.key.startsWith(activity) || (guest.rest && guest.rest.time < 1)) return
    draw(visitors)
    visitors.locate(guest, at)
    const pieces = crowd.bits.meshes.flatMap(drawn)
    seen.highest = Math.max(seen.highest, ...pieces.map(({ y }) => y))
    const places = pieces.map(({ x, z }) => `${(x - at.x).toFixed(3)} ${(z - at.z).toFixed(3)}`)
    seen[guest.rest ? "rest" : "way"].add(places.join())
  })
  return seen
}

test("parcels sway on the way and stand still beside whoever sits, a balloon is low enough for the door", () => {
  const [parcels, balloon] = [carrying("parcels"), carrying("balloon")]
  expect(parcels.way.size).toBeGreaterThan(20)
  expect(parcels.rest.size).toBe(1)
  expect(balloon.rest.size).toBeGreaterThan(20)
  expect(balloon.highest).toBeLessThan(0.75) // its middle; the door is 0.9 high
})

test("whoever tries on a hat has it on its head while it turns around", () => {
  const { crowd } = layer()
  for (const time of [1, 2, 3]) {
    crowd.clear()
    addHeld(crowd.bits, "fit", time, { x: 0, y: 0, z: 0, heading: 0 })
    const hat = crowd.bits.meshes.flatMap(drawn)
    expect(hat).toHaveLength(3)
    for (const { y } of hat) expect(y).toBeGreaterThan(0.4)
  }
  crowd.clear()
  addHeld(crowd.bits, "fit", TURNS.fit + 1, { x: 0, y: 0, z: 0, heading: 0 })
  expect(crowd.bits.meshes.flatMap(drawn)).toEqual([])
})

test("whoever reads has a book", () => {
  const { crowd, see } = guestAt("read")
  for (const book of see(crowd.bits.meshes).busy) expect(book.length).toBeGreaterThanOrEqual(4) // two covers and pages
})

test("a jackhammer stands before whoever digs, and is nowhere on the way there", () => {
  const { crowd, see } = guestAt("mine")
  const { onItsWay, busy } = see(crowd.bits.meshes.filter(({ geometry }) => geometry.type === "BoxGeometry")) // not its helmet
  expect(onItsWay.flat()).toEqual([])
  for (const pieces of busy) expect(pieces.length).toBe(2)
  expect(Math.max(...busy.flat().map(({ z }) => z))).toBeLessThan(0.6)
})

test("a pet that plays is drawn with the toy of its own color", () => {
  const pets = Array.from({ length: PET_COLORS }, (_, i) => ({ x: i * 2, y: 0, z: 4, heading: 0, roams: 1 }))
  const visitors = new Visitors({ ...single("eat"), pets }, { visits: [["eat"]], headcount: [0, 1] })
  const { crowd, draw } = layer()
  for (const pet of visitors.residents.values()) {
    for (const each of visitors.residents.values()) each.playing = each === pet ? 2 : undefined
    draw(visitors)
    const toy = new Bits(100)
    addTrick(toy, pet, pet.color, 2)
    expect(crowd.bits.meshes.map(drawn)).toEqual(toy.meshes.map(drawn))
  }
})

test.each([
  ["order", "🥤"],
  ["chat", undefined],
  ["browse", undefined],
] as const)("over a guest that comes to %s, the bubble says %s", (activity, bubble) => {
  const visitors = new Visitors(single(activity), { visits: [[activity]], headcount: [0, 1], order: "🥤" })
  const guest = visitors.all[0]!
  while (!guest.rest) visitors.advance(STEP)
  expect(currentStep(guest)!.stay!.bubble).toBe(bubble)
})

test.each(Object.keys(ROOMS) as RoomName[])(
  "the %s has as many guests as it says from the first picture on",
  async (name) => {
    const { plan } = await loadRoom(name)
    const [least, most] = ROOMS[name]!.headcount
    for (let k = 0; k < 20; k++) {
      const { all } = new Visitors(plan, ROOMS[name]!)
      const guests = all.filter((walker) => !isAway(walker) && !isStaff(walker)).length
      expect(guests).toBeGreaterThanOrEqual(least)
      expect(guests).toBeLessThanOrEqual(most)
    }
  },
)

test("in the Pet Shop, pets race through the tube, wander on the play floor and sit on the shelves", async () => {
  const { plan } = await loadRoom("petShop")
  const visitors = new Visitors(plan, ROOMS.petShop!)
  const pets = [...visitors.residents.values()]
  const racers = pets.filter(({ home }) => home!.round)
  const wanderers = pets.filter(({ home }) => home!.roams)
  expect(racers.length).toBeGreaterThan(1)
  expect(wanderers.length).toBeGreaterThan(1)
  expect(pets.length - racers.length - wanderers.length).toBeGreaterThan(10)
  // The round goes up at the left wall, over the door, down at the right wall, and back through both tubes in the floor.
  const round = racers[0]!.home!.round!
  expect(Math.max(...round.map(({ y }) => y))).toBeGreaterThan(2)
  expect(Math.max(...round.map(({ x }) => x)) - round[0]!.x).toBeGreaterThan(7)
  for (const side of [-1, 1]) expect(round.filter(({ x, y }) => x * side > 2 && y < -0.3).length).toBeGreaterThan(5)
  for (const { y, slide } of round) expect(slide !== undefined).toBe(y < 0 || y > 0.05) // in a tube, and else they hop

  const { pets: mesh, draw } = layer()
  const [through, back] = [new Set(), new Set()]
  watch(visitors, 200, () => {
    for (const racer of racers) {
      if (racer.x > 4 && racer.y > 1.5) through.add(racer)
      if (through.has(racer) && racer.route.length === 0 && racer.x === racer.home!.x) back.add(racer)
    }
    draw(visitors)
    const sold = visitors.all.flatMap(({ pet }) => (pet && !pet.home ? [pet] : []))
    expect(drawn(mesh)).toHaveLength(visitors.residents.size + sold.length) // each of them once, those with a guest too
  })
  expect([through.size, back.size]).toEqual([racers.length, racers.length])
})

test("in the Pet Shop, the tubes in the floor are hollow, and pets that race run in them, below the floor", async () => {
  const { visitors, room } = await petShop()
  const racers = [...visitors.residents.values()].filter(({ home }) => home!.round)
  // Everything that can't be seen through.
  const { groups, index, attributes } = room.geometry
  const solid = groups.filter(({ materialIndex }) => !room.materials[materialIndex!]!.transparent)
  const place = new THREE.Vector3()
  const corners = solid.flatMap(({ start, count }) =>
    Array.from({ length: count }, (_, i): Point =>
      place.fromBufferAttribute(attributes.position!, index!.getX(start + i)).toArray(),
    ),
  )
  const surface = surfaceOf(Array.from({ length: corners.length / 3 }, (_, i) => corners.slice(3 * i, 3 * i + 3)))
  const { pets: mesh, draw } = layer()
  /** For how long one was seen in the tube on the left and on the right, and any was under way. */
  const seen = { left: 0, right: 0 }
  let running = 0
  watch(visitors, 600, () => {
    if (racers.some(({ route }) => route.length > 0)) running += STEP
    draw(visitors)
    const all = drawn(mesh)
    for (const [i, racer] of [...visitors.residents.values()].entries()) {
      const { x, y, z } = all[i]!
      // Not where it comes down into the floor, or out, or goes far below everything.
      if (!racers.includes(racer) || y > -0.25 || y < -0.45 || z < -2.5) continue
      const bottom = surface([x, y, z], 0.4 - y)
      if (bottom > -0.01) continue // below the floor, the mat or a cushion
      if (Math.abs(x) < 3) seen[x < 0 ? "left" : "right"] += STEP
      expect(Math.abs(y - bottom - 0.03)).toBeLessThan(0.045) // it runs on the bottom
      for (const side of [-0.14, 0.14]) expect(surface([x + side, y + 0.12, z], 0)).toBeGreaterThan(-0.45) // between the walls
    }
  })
  expect(Math.min(seen.left, seen.right)).toBeGreaterThan(10)
  expect(running / 600).toBeGreaterThan(0.5)
})

/** The Pet Shop, with its keeper and those there who are busy with something. */
async function petShop() {
  const { plan, model: room } = await loadRoom("petShop")
  const visitors = new Visitors(plan, ROOMS.petShop!)
  const busy = (what: string) =>
    visitors.all.filter(({ rest, outing }) => rest && outing!.hangout.key.startsWith(`${what} `))
  const keeper = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("staff"))!
  return { plan, room, visitors, busy, keeper }
}

const placesOf = (pets: Iterable<Pet>) => new Map([...pets].map((pet) => [pet, { x: pet.x, y: pet.y, z: pet.z }]))

test("in the Pet Shop, a pet hops over from its place to whoever has ordered, leaves with it, and another one moves in", async () => {
  const { plan, visitors, busy, keeper } = await petShop()
  let before = placesOf(visitors.residents.values())
  const [bought, movedIn] = [new Set<Pet>(), new Set<Pet>()]
  let isEmpty = 0
  let longest = 0
  const first = new Set(visitors.residents.values())
  /** Those that nobody can buy, such as the racers. */
  const kept = [...first].filter(({ home }) => !home!.isForSale)
  let served: Walker[] = []
  watch(visitors, 1200, () => {
    for (const guest of served) expect(guest.rest !== undefined || guest.pet !== undefined).toBe(true) // none leaves without
    served = busy("order")
    const taken = visitors.all.flatMap(({ pet }) => (pet && !pet.home ? [pet] : []))
    const buyers = busy("order").filter(({ pet }) => pet)
    expect(buyers.length).toBeLessThan(2)
    expect(buyers.length > 0 && keeper.rest?.seconds !== Infinity).toBe(false) // it is at the counter
    for (const pet of taken) {
      // Somebody's own as of now, it is still about where it was in the shop.
      const was =
        before.get(pet) ?? [...before.values()].find(({ x, y, z }) => Math.hypot(x - pet.x, y - pet.y, z - pet.z) < 0.3)
      longest = Math.max(longest, was ? Math.hypot(pet.x - was.x, pet.y - was.y, pet.z - was.z) : Infinity)
      if (!buyers.some((buyer) => buyer.pet === pet)) bought.add(pet)
    }
    for (const pet of visitors.residents.values()) if (!first.has(pet) && pet.route.length === 0) movedIn.add(pet)
    if (visitors.residents.size < plan.pets.length) isEmpty += STEP
    expect(visitors.residents.size + taken.length).toBeLessThanOrEqual(plan.pets.length + 1)
    before = placesOf([...visitors.residents.values(), ...taken])
  })
  expect(bought.size).toBeGreaterThan(5)
  expect(movedIn.size).toBeGreaterThan(5)
  expect(isEmpty).toBeGreaterThan(100)
  expect(longest).toBeLessThan(0.35) // it never leaps
  expect(kept.length).toBeGreaterThan(5)
  expect(kept.filter((pet) => bought.has(pet))).toEqual([])
})

test("in the Pet Shop, no pet of the hutch hops through its walls or anything else", async () => {
  const { visitors } = await petShop()
  const isInside = solidsOf("rooms/petShop")
  const through = new Map<string, boolean>()
  watch(visitors, 1200, () => {
    for (const { x, y, z, home, route } of visitors.residents.values()) {
      const isAtHome = Math.hypot(x - home!.x, z - home!.z) < 0.7
      if (home!.y < 0.15 || home!.round || route.length === 0 || isAtHome) continue
      const place = [x, y, z].map((each) => each.toFixed(1)).join()
      if (!through.has(place)) through.set(place, isInside([x, y + 0.12, z]))
    }
  })
  expect(through.size).toBeGreaterThan(100)
  expect([...through].filter(([, isThrough]) => isThrough).map(([place]) => place)).toEqual([])
})

test("in the Pet Shop, the keeper goes to brush one pet after another, and is at the counter for longer than away", async () => {
  const { visitors, keeper } = await petShop()
  const { crowd, draw } = layer()
  const brushed = new Set<Pet>()
  let furthest = 0
  const [atCounter, brushing]: [number[], number[]] = [[0], []]
  watch(visitors, 1800, () => {
    const { rest, pet, toX, toY, toZ } = keeper
    if (rest?.seconds === Infinity) atCounter[atCounter.length - 1]! += STEP
    else if (atCounter.at(-1)! > 0) atCounter.push(0)
    if (rest?.pose !== "pet" || rest.time < 2) return
    brushed.add(pet!)
    brushing.push(Math.hypot(pet!.x - toX, pet!.z - toZ))
    draw(visitors)
    const near = drawn(crowd.bits.meshes[3]!).map(({ x, y, z }) =>
      Math.hypot(pet!.x - x, pet!.y + 0.15 - y, pet!.z - z),
    )
    furthest = Math.max(furthest, Math.min(...near))
    expect(pet!.y - toY).toBeLessThan(0.35)
    expect(Math.cos(keeper.heading - Math.atan2(pet!.x - toX, pet!.z - toZ))).toBeCloseTo(1)
  })
  expect(brushed.size).toBeGreaterThan(2)
  expect(Math.max(...brushing)).toBeLessThan(0.4)
  expect(furthest).toBeLessThan(0.16) // the brush is on the pet, however high that is
  expect(atCounter.length).toBeGreaterThan(8)
  expect(Math.min(...atCounter.slice(0, -1))).toBeGreaterThan(35)
})

test("in the Pet Shop, both leaves of the front door are out of the way of guests and pets that come and go, and closed for nobody", async () => {
  const { visitors, plan } = await petShop()
  const door = { ...plan.aisle[1]!, z: -2.23 * 1.55 }
  const at = { x: 0, y: 0, z: 0 }
  let [passing, moving, others] = [0, 0, 0]
  let [before, swing, closest, ajar, inward] = [0.4, 0, Infinity, 0, 0]
  const seen = new THREE.Matrix4()
  watch(visitors, 900, () => {
    const bits = new Bits(100)
    addRoomParts(bits, "petShop", visitors.clock, visitors)
    // The middle of each leaf, which is drawn first.
    const mesh = bits.meshes.find(({ geometry }) => geometry.type === "BoxGeometry")!
    const boxes = drawn(mesh)
    const leaves = [boxes[0]!, boxes[boxes.length / 2]!]
    /** How far something is from the nearest leaf, on the floor. */
    const toLeaf = ({ x, z }: Point3) =>
      Math.min(
        ...[0, boxes.length / 2].map((i) => {
          mesh.getMatrixAt(i, seen)
          const [wide, middle] = [new THREE.Vector3(), new THREE.Vector3().setFromMatrixPosition(seen)]
          wide.setFromMatrixColumn(seen, 0).divideScalar(2)
          const leaf = new THREE.Line3(middle.clone().sub(wide), middle.clone().add(wide))
          const place = new THREE.Vector3(x, middle.y, z)
          return leaf.closestPointToPoint(place, true, new THREE.Vector3()).distanceTo(place)
        }),
      )
    swing = Math.max(swing, Math.abs(leaves[1]!.x - before))
    before = leaves[1]!.x
    inward = Math.max(inward, ...leaves.map(({ z }) => z - door.z))
    const far = visitors.all.map((walker) => {
      visitors.locate(walker, at)
      if (!walker.rest) closest = Math.min(closest, toLeaf(at))
      return walker.rest ? Infinity : dist(at, door)
    })
    const pets = [...visitors.residents.values()].filter(({ y }) => y < 1)
    closest = Math.min(closest, ...pets.map(toLeaf))
    const near = pets.map((pet) => dist(pet, door))
    if (Math.min(...near) < 0.4) moving++
    far.push(...near)
    if (Math.min(...far) < 0.4) {
      passing++
    } else if (Math.min(...far) > 2) {
      others++
      ajar = Math.max(ajar, ...leaves.map(({ z }) => Math.abs(z - door.z)))
    }
  })
  expect(Math.min(passing, others)).toBeGreaterThan(100)
  expect(closest).toBeGreaterThan(0.2)
  expect(Math.max(ajar, inward)).toBeLessThan(0.01)
  expect(swing).toBeLessThan(2.5 * STEP) // they never jump
  expect(moving).toBeGreaterThan(5) // pets that move in come by it too
})

test("in the Pet Shop, the closed doors fill their frame", () => {
  const isInside = solidsOf("rooms/petShop")
  const bits = new Bits(100)
  addRoomParts(bits, "petShop", 0, { all: [] } as never)
  const doors = new THREE.Box3()
  for (const mesh of bits.meshes) {
    mesh.computeBoundingBox()
    if (mesh.count > 0) doors.union(mesh.boundingBox!)
  }
  const { min, max } = doors
  const [middle, z] = [(min.y + max.y) / 2, -2.23 * 1.55]
  const around: Point[] = [
    [min.x - 0.05, middle, z],
    [max.x + 0.05, middle, z],
    [0, min.y - 0.03, z],
    [0, max.y + 0.05, z],
  ]
  expect(around.map(isInside)).toEqual([true, true, true, true])
  const within: Point[] = [
    [min.x + 0.05, middle, z],
    [max.x - 0.05, middle, z],
    [0, min.y + 0.05, z],
    [0, max.y - 0.05, z],
  ]
  expect(within.map(isInside)).toEqual([false, false, false, false])
})

test("in the Pet Shop, a pet brings back the ball that is thrown for it, while no other one plays, and its friend takes the ball home", async () => {
  const { visitors, busy } = await petShop()
  /** What each guest does with the ball. */
  const seen = new Map<Walker, string[]>()
  const { crowd, draw } = layer()
  const color = new THREE.Color()
  let takenHome = 0
  watch(visitors, 1800, () => {
    const throwers = busy("fetch")
    const leaving = visitors.all.filter(({ rest, outing }) => !rest && outing!.hangout.key === AWAY)
    takenHome += leaving.filter((walker) => currentStep(walker)?.gear === "ball").length
    expect(throwers.length).toBeLessThan(2)
    draw(visitors)
    const balls = crowd.bits.meshes.flatMap((mesh) =>
      drawn(mesh).filter((_, i) => {
        mesh.getColorAt(i, color)
        return color.getHex() === 0xd2ee3c
      }),
    )
    expect(balls.length).toBe(
      visitors.all.filter((walker) => currentStep(walker)?.gear === "ball" && !isAway(walker)).length,
    )
    for (const thrower of throwers) {
      const { rest, pet } = thrower
      const isPlaying = [...visitors.residents.values()].some(({ playing }) => playing !== undefined)
      expect(rest!.pose !== "stand" && isPlaying).toBe(false)
      const far = balls[0]!.distanceTo(new THREE.Vector3(thrower.toX, thrower.toY, thrower.toZ))
      const now = pet?.carries ? "carried" : far > 1.5 ? "far" : undefined
      if (!seen.has(thrower)) seen.set(thrower, [])
      const list = seen.get(thrower)!
      if (now && list.at(-1) !== now) list.push(now)
    }
  })
  expect(takenHome).toBeGreaterThan(20)
  const all = [...seen.values()].flat()
  expect(all.length).toBeGreaterThan(20)
  for (const list of seen.values()) for (const [i, each] of list.entries()) expect(each).toBe(["far", "carried"][i % 2])
})

test.each([
  "igloo",
  "boilerRoom",
  "spa",
  "hotel",
  "attic",
  "surfShop",
  "dojo",
  "sportShop",
  "school",
  "skiLodge",
  "beacon",
] as const)("in the %s, two who had company don't walk away inside each other", async (name) => {
  const { plan } = await loadRoom(name)
  const visitors = new Visitors(plan, ROOMS[name]!)
  /** What each did last, where and until when, and for how long two partners have walked in the same place. */
  const last = new Map<number, { what: string; at: THREE.Vector3; heading: number; until: number }>()
  const merged = new Map<string, number>()
  let longest = 0
  watch(visitors, 1200, () => {
    for (const [i, { rest, outing, toX, toY, toZ, heading }] of visitors.all.entries())
      if (rest)
        last.set(i, {
          what: outing!.hangout.key.split(" ")[0]!,
          at: new THREE.Vector3(toX, toY, toZ),
          heading,
          until: visitors.clock,
        })
    const walking = visitors.all.flatMap((walker, i) => {
      const at = { x: 0, y: 0, z: 0 }
      visitors.locate(walker, at)
      return walker.rest || !last.has(i) ? [] : [[i, at] as const]
    })
    for (const [i, a] of walking)
      for (const [j, b] of walking) {
        const [one, other] = [last.get(i)!, last.get(j)!]
        // Close by and face to face, unlike those on the mat or at the table beside theirs.
        const werePartners =
          one.what === other.what &&
          one.at.distanceTo(other.at) < 1.4 &&
          Math.cos(one.heading - other.heading) < -0.5 &&
          Math.cos(one.heading - Math.atan2(other.at.x - one.at.x, other.at.z - one.at.z)) > 0.8 &&
          Math.abs(one.until - other.until) < 3
        if (i >= j || !["chat", "game", "duel"].includes(one.what) || !werePartners) continue
        const isMerged = Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z) < 0.15
        const time = isMerged ? (merged.get(`${i} ${j}`) ?? 0) + STEP : 0
        merged.set(`${i} ${j}`, time)
        longest = Math.max(longest, time)
      }
  })
  expect(longest).toBeLessThan(1.5)
})

test("in the Dojo, two on a mat duel in whole rounds, as far apart as what they throw flies, and one of them wins each", async () => {
  const { plan } = await loadRoom("dojo")
  const visitors = new Visitors(plan, ROOMS.dojo!)
  const since = new Map<Walker, number>()
  /** How far off a whole round each duel begins and ends, and how many of the two win, in each picture. */
  const [starts, ends, winners]: [number[], number[], number[]] = [[], [], []]
  /** How far off a whole round each was last. */
  const off = new Map<Walker, number>()
  let lowest = Infinity
  const bits = new Bits(20)
  watch(visitors, 600, () => {
    const all = visitors.all.filter(({ rest }) => rest?.pose === "duel")
    for (const walker of since.keys()) if (!all.includes(walker) && since.delete(walker)) ends.push(off.get(walker)!)
    for (const one of all) {
      const far = ({ toX, toZ }: Walker) => Math.hypot(toX - one.toX, toZ - one.toZ)
      const other = all.find((each) => each !== one && far(each) < 1)!
      expect(far(other)).toBeCloseTo(OPPONENT)
      const [own, others] = [one, other].map((each) => dueling(visitors.clock - currentStep(each)!.stay!.offset!))
      bits.clear()
      addHeld(bits, "duel", visitors.clock - currentStep(one)!.stay!.offset!, { x: 0, y: 0, z: 0, heading: 0 })
      lowest = Math.min(lowest, ...bits.meshes.flatMap(drawn).map(({ y }) => y))
      off.set(one, Math.min(own!.t, DUEL.round - own!.t))
      if (!since.has(one)) since.set(one, visitors.clock)
      // Those who are at it from the first picture on are somewhere in it.
      if (since.get(one) === visitors.clock && visitors.clock > 1) starts.push(off.get(one)!)
      if (own!.t > 1 && own!.t < 5) winners.push(Number(own!.isWinner) + Number(others!.isWinner))
    }
  })
  expect(starts.length).toBeGreaterThan(20)
  expect(Math.max(...starts)).toBeLessThan(STEP)
  expect(Math.max(...ends)).toBeLessThan(2 * STEP)
  expect(new Set(winners)).toEqual(new Set([1]))
  expect(lowest).toBeGreaterThan(0) // nothing bursts down through the mat
})

test("in the Dojo, hardly anybody waits alone at a mat, and each great door opens for whoever bows before it", async () => {
  const { plan, pieces } = await loadRoom("dojo")
  const visitors = new Visitors(plan, ROOMS.dojo!)
  let [alone, atMats] = [0, 0]
  /** The doors that have been wide open, each with the farthest that anybody was from it who had it open. */
  const opened = new Map<string, number>()
  let [before, fastest] = [0, 0]
  watch(visitors, 1800, () => {
    movePieces("dojo", pieces, visitors.clock, visitors)
    const resting = visitors.all.filter(({ rest }) => rest)
    const mats = resting.filter(({ outing }) => outing!.hangout.key.startsWith("duel"))
    atMats += mats.length
    alone += mats.filter(({ rest }) => rest!.pose === "stand").length
    const turned = pieces["waterLeft"]!.rotation.y
    if (visitors.clock > 1) fastest = Math.max(fastest, Math.abs(turned - before))
    before = turned
    for (const name of ["fire", "water", "snow"]) {
      const [left, right] = [pieces[`${name}Left`]!, pieces[`${name}Right`]!]
      expect(right.rotation.y).toBeCloseTo(-left.rotation.y) // both away from whoever stands there
      expect(left.rotation.y).toBeGreaterThanOrEqual(0)
      if (left.rotation.y < 0.01) continue
      const middle = left.position.clone().lerp(right.position, 0.5)
      const far = resting
        .filter(({ rest }) => rest!.pose === "honor" && rest!.time > 1 && rest!.time < HONOR.lasts - 1)
        .map(({ toX, toZ }) => Math.hypot(toX - middle.x, toZ - middle.z))
      expect(Math.min(...far)).toBeLessThan(1.5)
      if (left.rotation.y > 1.3) opened.set(name, Math.max(opened.get(name) ?? 0, ...far))
    }
  })
  expect(fastest).toBeLessThan(0.25) // and never jumps
  expect([...opened.keys()].toSorted()).toEqual(["fire", "snow", "water"])
  expect(atMats).toBeGreaterThan(3 * 18000)
  expect(alone / atMats).toBeLessThan(0.15)
})

test("in the Lighthouse, a band plays one song together, bows while those who listen clap, and nobody leaves in the middle", async () => {
  const { plan } = await loadRoom("lighthouse")
  const visitors = new Visitors(plan, ROOMS.lighthouse!)
  const band = new Set(["play", "drum", "sing", "guitar", "tuba", "maracas"])
  /** What musicians and listeners were seen doing during songs and after them, and how many played at a time. */
  const seen = { song: new Set<string>(), applause: new Set<string>() }
  const sizes: number[] = []
  let early = 0
  let shortest = Infinity
  const busy = () => visitors.all.flatMap((walker) => (walker.rest ? [walker.outing!.hangout.key.split(" ")[0]!] : []))
  watch(visitors, 1800, () => {
    const now = visitors.clock % (SONG + APPLAUSE)
    const isSong = now < SONG
    for (const { rest, outing } of visitors.all) {
      const what = outing!.hangout.key.split(" ")[0]!
      if (rest && (band.has(what) || what === "watch"))
        seen[isSong ? "song" : "applause"].add(`${what === "watch" ? what : "band"} ${rest.pose}`)
      if (!rest || !(band.has(what) || what === "watch")) continue
      if (isSong && rest.seconds - rest.time < 0.2) early++
      shortest = Math.min(shortest, rest.seconds)
    }
    if (isSong) sizes.push(busy().filter((what) => band.has(what)).length)
  })
  expect([...seen.song].toSorted()).toEqual([
    "band blow",
    "band play",
    "band shake",
    "band strum",
    "band sway",
    "watch sit",
  ])
  expect([...seen.applause].toSorted()).toEqual(["band bow", "watch clap"])
  expect(early).toBe(0)
  expect(shortest).toBeGreaterThan(15) // nobody comes only to go again
  expect(sizes.reduce((sum, size) => sum + size, 0) / sizes.length).toBeGreaterThan(4)
  expect(sizes.filter((size) => size < 3).length / sizes.length).toBeLessThan(0.1)
})

test("in the Lighthouse, penguins get onto the stage by its stairs, and never through its side", async () => {
  const { plan } = await loadRoom("lighthouse")
  const flights = plan.stairs!.filter((way) => way.at(-1)!.y > 0)
  expect(flights).toHaveLength(3)
  const visitors = new Visitors(plan, ROOMS.lighthouse!)
  const stage = flights[0]!.at(-1)!.y
  const bottoms = flights.map((stairs) => stairs.findLast(({ y }) => y === 0)!)
  const climbs = new Set<object>() // each step up or down, once
  let waded = 0
  watch(visitors, 900, () => {
    for (const { fromX, fromY, fromZ, toX, toY, toZ, outing } of visitors.all) {
      const isStage = (y: number) => Math.abs(y - stage) < 0.2
      if (isStage(fromY) === isStage(toY)) continue
      const floor = isStage(toY) ? { x: fromX, z: fromZ } : { x: toX, z: toZ }
      climbs.add(outing!.hangout.steps[outing!.step]!)
      if (Math.min(...bottoms.map(({ x, z }) => Math.hypot(x - floor.x, z - floor.z))) > 0.6) waded++
    }
  })
  expect(climbs.size).toBeGreaterThan(20)
  expect(waded).toBe(0)
})

test("in the Lighthouse, the tuba comes and goes without bumping into those who sit", async () => {
  const { plan } = await loadRoom("lighthouse")
  const visitors = new Visitors(plan, ROOMS.lighthouse!)
  const [tuba, seat] = [new THREE.Vector3(), new THREE.Vector3()]
  const ways = new Set<object>()
  let closest = Infinity
  watch(visitors, 1800, () => {
    for (const walker of visitors.all) {
      if (walker.rest || currentStep(walker)?.gear !== "tuba") continue
      ways.add(walker.outing!)
      visitors.locate(walker, tuba)
      for (const other of visitors.all) {
        if (!["sit", "clap", "play"].includes(other.rest?.pose ?? "")) continue
        visitors.locate(other, seat)
        closest = Math.min(closest, tuba.distanceTo(seat))
      }
    }
  })
  expect(ways.size).toBeGreaterThan(5)
  expect(closest).toBeGreaterThan(0.55)
})

test("in the Underground Pool, penguins swim lengths on the water, in lanes of their own, and climb out at the other end", async () => {
  const { plan } = await loadRoom("undergroundPool")
  expect(plan.lanes).toHaveLength(2)
  const visitors = new Visitors(plan, ROOMS.undergroundPool!)
  const { crowd, draw } = layer()
  let swims = 0
  /** How many small things are drawn for each swimmer, now and then. */
  const pieces: number[] = []
  /** The highest each was on its way over the edge, and who is on the way right now. */
  const over = new Map<Step, number>()
  let hopping = new Set<Step>()
  const place = { x: 0, y: 0, z: 0 }
  watch(visitors, 600, () => {
    hopping = new Set()
    for (const walker of visitors.all) {
      const step = currentStep(walker)
      if (step?.gait !== "hop" || walker.toY === visitors.water) continue
      if (walker.toY > 0) {
        visitors.locate(walker, place)
        over.set(step, Math.max(over.get(step) ?? 0, place.y))
        hopping.add(step)
        continue
      }
      expect(walker.length).toBeLessThan(1) // from right by the edge
      expect(plan.lanes!.some(([, , , out]) => walker.toX === out.x && walker.toZ === out.z)).toBe(true)
    }
    const swimmers = visitors.all.filter((walker) => currentStep(walker)?.gait === "swim")
    const lanes = swimmers.map((walker) => plan.lanes!.findIndex(([, { z }]) => Math.abs(z - walker.toZ) < 0.01))
    expect(new Set(lanes).size).toBe(swimmers.length) // one in each, and none beside them
    expect(lanes).not.toContain(-1)
    for (const { toY, asideX, asideZ } of swimmers) {
      expect(toY).toBe(visitors.water)
      expect(Math.hypot(asideX, asideZ)).toBeCloseTo(0)
    }
    if (swimmers.length === 0 || swims++ % 50 > 0) return
    draw(visitors)
    pieces.push(crowd.bits.meshes.flatMap(drawn).length / swimmers.length)
  })
  for (const step of hopping) over.delete(step) // it has not been at its highest yet
  expect(over.size).toBeGreaterThan(10)
  expect(Math.min(...over.values())).toBeGreaterThan(visitors.water + 0.1) // clear of the edge
  expect(Math.min(...pieces)).toBeGreaterThanOrEqual(3) // its wake
  expect(swims * STEP).toBeGreaterThan(150) // seconds with somebody in the water
})

test("the Underground Pool is sunk into the floor, with water in it that one looks through", async () => {
  const { plan, model: room } = await loadRoom("undergroundPool")
  const mesh = new THREE.Mesh(room.geometry, room.materials)
  const isClear = ({ face }: THREE.Intersection) => room.materials[face!.materialIndex]!.transparent
  /** What a ray meets that can't be seen through, and the water before that. */
  const look = (from: THREE.Vector3, to: THREE.Vector3) => {
    const met = new THREE.Raycaster(from, to).intersectObject(mesh)
    return { solid: met.find((each) => !isClear(each))!, water: met.find(isClear) }
  }
  for (const [, near, far] of plan.lanes!)
    for (const share of [0, 0.25, 0.5, 0.75, 1]) {
      const at = new THREE.Vector3().copy(near as THREE.Vector3).lerp(far as THREE.Vector3, share)
      const { solid, water } = look(at.clone().setY(at.y + 0.03), new THREE.Vector3(0, -1, 0))
      expect(Math.abs(water!.point.y - at.y)).toBeLessThan(0.03) // swimmers are on it
      expect(solid.point.y).toBeLessThan(at.y - 0.5)
      for (const [x, z] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ] as const) {
        const wall = look(at.clone().setY(at.y - 0.3), new THREE.Vector3(x, 0, z)).solid
        expect(wall.distance).toBeGreaterThan(0.25)
        expect(wall.distance).toBeLessThan(6)
      }
    }
})

test("in the Underground Pool, about as many guests leave by the green door as by the tunnel", async () => {
  const { plan } = await loadRoom("undergroundPool")
  const visitors = new Visitors(plan, ROOMS.undergroundPool!)
  const left = new Map<object, boolean>()
  watch(visitors, 1800, () => {
    for (const walker of visitors.all.filter(isAway))
      left.set(walker.outing!, dist({ x: walker.toX, y: 0, z: walker.toZ }, plan.backDoor!) < 0.01)
  })
  const byGreenDoor = [...left.values()].filter(Boolean).length
  expect(byGreenDoor / left.size).toBeGreaterThan(0.3)
  expect(byGreenDoor / left.size).toBeLessThan(0.7)
})

/** How a swimmer holds itself at an end of its lane, if it is at one. */
const atTheEdge = ({ rest, outing }: Walker) => (outing!.hangout.key.startsWith("lengths") ? rest?.pose : undefined)

test("two who are at the start of their lanes jump in together, and the first one out celebrates", async () => {
  const { plan } = await loadRoom("undergroundPool")
  const visitors = new Visitors(plan, ROOMS.undergroundPool!)
  const seen = { stand: 0, shiver: 0, rejoice: 0 }
  const last = new Map<Walker, string | undefined>()
  /** When each jumped in, and how far apart two did who had stood there together. */
  const gaps: number[] = []
  let jumped = -Infinity
  /** Those who jumped in together, until one of them is out. */
  const racing = new Set<Walker>()
  let lastIn: Walker | undefined
  watch(visitors, 1800, () => {
    const out: Walker[] = []
    for (const walker of visitors.all) {
      const [before, now] = [last.get(walker), atTheEdge(walker)]
      last.set(walker, now)
      if (now && now !== before) seen[now as keyof typeof seen]++
      if (before === "stand" && !now) {
        if (visitors.clock - jumped < 5) {
          gaps.push(visitors.clock - jumped)
          racing.clear()
          racing.add(lastIn!).add(walker)
        }
        jumped = visitors.clock
        lastIn = walker
      }
      if ((now === "shiver" || now === "rejoice") && now !== before) out.push(walker)
    }
    // Of those who race, one of the first out, and nobody else.
    const isDecided = racing.size === 2 && out.some((walker) => racing.has(walker))
    expect(out.filter(({ rest }) => rest!.pose === "rejoice")).toHaveLength(isDecided ? 1 : 0)
    if (isDecided) racing.clear()
  })
  expect(gaps.length).toBeGreaterThan(5)
  expect(Math.max(...gaps)).toBeLessThan(0.2)
  expect(seen.rejoice).toBeGreaterThan(5)
  expect(seen.rejoice).toBeLessThanOrEqual(gaps.length)
  expect(seen.shiver).toBeGreaterThanOrEqual(seen.rejoice)
})

const isSwimming = (walker: Walker) => !walker.rest && currentStep(walker)?.gait === "swim"

test("some are already swimming when the Underground Pool opens", async () => {
  const { plan } = await loadRoom("undergroundPool")
  const openings = Array.from({ length: 20 }, () => new Visitors(plan, ROOMS.undergroundPool!))
  expect(openings.filter(({ all }) => all.some(isSwimming)).length).toBeGreaterThan(5)
})

test("on the way to its lane, no swimmer walks through one who waits at the other", async () => {
  const { plan } = await loadRoom("undergroundPool")
  const visitors = new Visitors(plan, ROOMS.undergroundPool!)
  const at = { x: 0, y: 0, z: 0 }
  let nearest = Infinity
  watch(visitors, 3600, () => {
    const waiting = visitors.all.filter((walker) => atTheEdge(walker) === "stand")
    for (const walker of visitors.all) {
      if (walker.rest || !walker.outing!.hangout.key.startsWith("lengths")) continue
      visitors.locate(walker, at)
      for (const { toX, toZ } of waiting) nearest = Math.min(nearest, Math.hypot(toX - at.x, toZ - at.z))
    }
  })
  expect(nearest).toBeGreaterThan(0.3)
  expect(nearest).toBeLessThan(2) // so there was somebody to pass
})

test.each([
  ["pizzaParlor", "eat"],
  ["coffeeShop", "drink"],
] as const)("in the %s, whoever sits down waits until the waiter comes, and only then can %s", async (room, does) => {
  const { plan } = await loadRoom(room)
  const visitors = new Visitors(plan, ROOMS[room]!)
  const waiter = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("wait"))!
  /** What each guest at a table was last seen doing. */
  const last = new Map<Walker, string>()
  let [served, unserved] = [0, 0]
  /** Where the waiter stands between two guests. */
  const posts = new Set<string>()
  const waits: number[] = []
  /** When each guest last sat down, and when those did who were served, one after the other. */
  const satDown = new Map<Walker, number>()
  const order: number[] = []
  watch(visitors, 1800, () => {
    for (const guest of visitors.all) {
      const isAtTable = guest.rest && guest.outing!.hangout.key.startsWith(does)
      const pose = isAtTable ? guest.rest!.pose : ""
      const [before, now] = [last.get(guest), pose === "clap" ? "sit" : pose] // for the music, while it waits
      last.set(guest, now)
      if (now === "sit" && before !== "sit") satDown.set(guest, visitors.clock)
      if (before === "sit" && now === does) {
        served++
        const [x, z] = [guest.toX - waiter.toX, guest.toZ - waiter.toZ]
        const isFacing = Math.abs(Math.sin((Math.atan2(x, z) - waiter.heading) / 2)) < 0.1
        // Before the guest and turned to it, but not on top of it, with all of its food.
        if (!waiter.rest || !isFacing || Math.hypot(x, z) > 1.2 || Math.hypot(x, z) < 0.7 || guest.rest!.time > 0.2)
          unserved++
        order.push(satDown.get(guest)!)
        waits.push(visitors.clock - satDown.get(guest)!)
      }
    }
    if (waiter.rest?.seconds === Infinity) posts.add(`${waiter.toX} ${waiter.toZ}`)
    expect(visitors.all.filter(({ outing }) => outing?.hangout.wears === "apron")).toEqual([waiter])
  })
  expect(served).toBeGreaterThan(50)
  expect(unserved).toBe(0)
  const { x, z } = plan.spots.find(({ activity }) => activity === "wait")!
  expect([...posts]).toEqual([`${x} ${z}`])
  expect(order).toEqual(order.toSorted((a, b) => a - b)) // whoever has waited longest comes first
  expect(waits.reduce((sum, time) => sum + time, 0) / waits.length).toBeLessThan(25)
})

test("in the Coffee Shop, the waiter only takes coffees that the barista has made, which are never more than fit on the counter", async () => {
  const { plan } = await loadRoom("coffeeShop")
  const visitors = new Visitors(plan, ROOMS.coffeeShop!)
  const doing = (activity: string) => visitors.all.find(({ outing }) => outing!.hangout.key.startsWith(activity))!
  const [barista, waiter] = [doing("barista"), doing("wait")]
  const cups = () => currentStep(barista)!.stay!.cups!
  let [ready, made, taken, last] = [cups() - 1, 0, 0, barista.rest!.time]
  let wasCarrying = false
  watch(visitors, 900, () => {
    const { time } = barista.rest!
    if (time >= BREW.ready && last < BREW.ready) made++
    last = time
    const isCarrying = currentStep(waiter)!.gear === "coffee"
    if (isCarrying && !wasCarrying) taken++
    wasCarrying = isCarrying
    ready = cups() - Number(time < BREW.ready)
    expect(ready).toBe(2 + made - taken)
    expect(ready).toBeGreaterThanOrEqual(0)
    expect(cups()).toBeLessThanOrEqual(3)
  })
  expect(made).toBeGreaterThan(30)
})

test("in the Coffee Shop, the waiter takes nothing while the only coffee is still being made", async () => {
  const { plan } = await loadRoom("coffeeShop")
  const visitors = new Visitors(plan, ROOMS.coffeeShop!)
  const doing = (activity: string) => visitors.all.find(({ outing }) => outing!.hangout.key.startsWith(activity))!
  const [barista, waiter] = [doing("barista"), doing("wait")]
  let refused = 0
  watch(visitors, 600, () => {
    const { stay } = currentStep(barista)!
    // Nothing is there but the one being made, however long that takes.
    if (barista.rest!.time > 1 && barista.rest!.time < 5) Object.assign(barista.rest!, { time: 1 })
    stay!.cups = 1
    expect(currentStep(waiter)!.gear).toBe("emptyTray")
    if (visitors.all.some(({ rest, outing }) => rest?.pose === "sit" && outing!.hangout.key.startsWith("drink")))
      refused++
  })
  expect(refused).toBeGreaterThan(100)
})

test("in the Coffee Shop, nobody puts the cloth away in the middle of wiping, and no cup jumps as it is put down", async () => {
  const { plan } = await loadRoom("coffeeShop")
  const visitors = new Visitors(plan, ROOMS.coffeeShop!)
  const doing = (activity: string) => visitors.all.find(({ outing }) => outing!.hangout.key.startsWith(activity))!
  const [barista, mixer] = [doing("barista"), doing("mixer")]
  let [before, idle, cups] = [barista.rest!.time, 0, 0]
  let [starts, taken, cutShort, jumps] = [0, 0, 0, 0]
  watch(visitors, 1800, () => {
    const { time } = barista.rest!
    const now = currentStep(barista)!.stay!.cups!
    if (time < before) starts++
    if (time < before && wiping(before - BREW.ends).busy > 0.5) cutShort++
    if (mixer.rest!.time < idle && idle > BLEND.ends && wiping(idle - BLEND.ends).busy > 0.5) cutShort++
    if (now < cups) taken++
    if (now < cups && time > BREW.back + STEP && time < BREW.ready) jumps++
    ;[before, idle, cups] = [time, mixer.rest!.time, now]
  })
  expect(Math.min(starts, taken)).toBeGreaterThan(50)
  expect({ cutShort, jumps }).toEqual({ cutShort: 0, jumps: 0 })
})

test("in the Coffee Shop, the coffees stand on the counter", async () => {
  const { plan } = await loadRoom("coffeeShop")
  const surface = surfaceOf(trianglesOf("rooms/coffeeShop"))
  const barista = plan.spots.find(({ activity }) => activity === "barista")!
  const bits = new Bits(30)
  addCups(bits, barista, BREW.ready, 3)
  const mugs = bits.meshes.filter((_, i) => i !== 0).flatMap(drawn) // without the steam
  for (const { x, y, z } of mugs) expect(Math.abs(y - surface([x, y, z], 0.05))).toBeLessThan(0.12)
})

/** Where the cups are, each as its mug, its coffee and its handle, without the steam. */
function cupsAt(time: number) {
  const bits = new Bits(30)
  addCups(bits, { x: 0, y: 0, z: 0, heading: 0 }, time, 3)
  return bits.meshes.filter((_, i) => i !== 0).flatMap(drawn)
}

test("a coffee stands still from when the barista puts it on the counter, beside those that are there", () => {
  const [before, after] = [cupsAt(BREW.ready - 0.001), cupsAt(BREW.ready)]
  expect(after).toHaveLength(9)
  for (const point of after) expect(Math.min(...before.map((each) => each.distanceTo(point)))).toBeLessThan(0.01)
})

test("in the Coffee Shop, the fruit is mixed in the blender, between its foot and its lid, and all of it goes into the glass", async () => {
  const { plan } = await loadRoom("coffeeShop")
  const surface = surfaceOf(trianglesOf("rooms/coffeeShop"))
  const mixer = plan.spots.find(({ activity }) => activity === "mixer")!
  const mango = 0xf7a32a
  /** What is drawn at some moment, with how wide and tall each piece is: only fruit in the blender is so wide. */
  const seenAt = (time: number) => {
    const bits = new Bits(30)
    addHeld(bits, "blend", time, mixer, mango)
    const [matrix, size, color] = [new THREE.Matrix4(), new THREE.Vector3(), new THREE.Color()]
    return bits.meshes.flatMap((mesh) =>
      drawn(mesh).map((at, i) => {
        mesh.getMatrixAt(i, matrix)
        mesh.getColorAt(i, color)
        size.setFromMatrixScale(matrix)
        return { x: at.x, y: at.y, z: at.z, r: size.x / 2, tall: size.y, isMango: color.getHex() === mango }
      }),
    )
  }
  const layers = seenAt(BLEND.pours - 0.1).filter(({ r }) => r > 0.125)
  expect(layers.map(({ isMango }) => isMango)).toEqual([true, true, true])
  const [low, high] = [layers[0]!, layers[2]!]
  for (const [side, ahead] of [
    [low.r, 0],
    [-low.r, 0],
    [0, low.r],
    [0, -low.r],
  ] as const) {
    const [x, z] = [low.x + side * 0.95, low.z + ahead * 0.95]
    const lid = surface([x, high.y, z], 1)
    expect(lid).toBeGreaterThan(high.y + high.tall)
    expect(Math.abs(low.y - surface([x, low.y, z], 0.03))).toBeLessThan(0.03)
  }
  const after = seenAt(BLEND.filled)
  expect(after.filter(({ r }) => r > 0.125)).toHaveLength(0)
  expect(after.some(({ isMango }) => isMango)).toBe(true)
})

test("in the Coffee Shop, the front door opens outward for whoever comes or goes, and fills its frame for nobody", async () => {
  const { plan } = await loadRoom("coffeeShop")
  const visitors = new Visitors(plan, ROOMS.coffeeShop!)
  const bits = new Bits(300)
  const boxes = bits.meshes.find(({ geometry }) => geometry.type === "BoxGeometry")!
  const door = { x: plan.aisle[1]!.x, y: 0.15 * 1.55, z: -2.25 * 1.55 }
  const at = { x: 0, y: 0, z: 0 }
  const [passing, others]: [number[], number[]] = [[], []]
  watch(visitors, 300, () => {
    bits.clear()
    addRoomParts(bits, "coffeeShop", visitors.clock, visitors)
    const walkers = visitors.all.filter((walker) => !walker.rest)
    const near = Math.min(
      ...walkers.map((walker) => {
        visitors.locate(walker, at)
        return dist(at, door)
      }),
    )
    // How far outside the wall the farthest piece of the door is.
    const opened = Math.max(...drawn(boxes).map(({ z }) => door.z - z))
    if (near < 0.3) passing.push(opened)
    else if (near > 2) others.push(opened)
  })
  expect(passing.length).toBeGreaterThan(20)
  expect(Math.min(...passing)).toBeGreaterThan(0.5)
  expect(others.length).toBeGreaterThan(20)
  expect(Math.max(...others)).toBeLessThan(0.01)
  // The closed leaf leaves no gap in the wall that anybody could look through.
  bits.clear()
  addRoomParts(bits, "coffeeShop", 0, { ...visitors, all: [] })
  const [leaf, middle, size] = [new THREE.Matrix4(), new THREE.Vector3(), new THREE.Vector3()]
  boxes.getMatrixAt(0, leaf)
  leaf.decompose(middle, new THREE.Quaternion(), size)
  const isSolid = solidsOf("rooms/coffeeShop")
  for (const [far, isWall] of [
    [-0.03, false],
    [0.04, true],
  ] as const) {
    for (const side of [-1, 1]) expect(isSolid([middle.x + side * (size.x / 2 + far), middle.y, door.z])).toBe(isWall)
    expect(isSolid([middle.x, middle.y + size.y / 2 + far, door.z])).toBe(isWall)
  }
  expect(middle.y - size.y / 2).toBeCloseTo(door.y)
})

test("in the Coffee Shop, whoever sits at the juice bar gets the smoothie that has just been mixed", async () => {
  const { plan } = await loadRoom("coffeeShop")
  const visitors = new Visitors(plan, ROOMS.coffeeShop!)
  const mixer = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("mixer"))!
  const last = new Map<Walker, string | undefined>()
  const colors: (number | undefined)[] = []
  let before = mixer.rest!.time
  let wrong = 0
  watch(visitors, 900, () => {
    for (const guest of visitors.all.filter(({ outing }) => outing!.hangout.key.startsWith("smoothie"))) {
      const isServed = last.get(guest) === "sit" && guest.rest?.pose === "drink"
      last.set(guest, guest.rest?.pose)
      if (!isServed) continue
      const { color } = currentStep(guest)!.stay!
      colors.push(color)
      // The glass has gone all the way over the counter, and straight at the guest.
      const toward = Math.atan2(guest.toX - mixer.toX, guest.toZ - mixer.toZ)
      const hasCome = before > BLEND.served - 2 * STEP && Math.abs(toward - mixer.heading) < 0.05
      if (!hasCome || color !== currentStep(mixer)!.stay!.color) wrong++
    }
    before = mixer.rest!.time
  })
  expect(wrong).toBe(0)
  expect(colors.length).toBeGreaterThan(15)
  expect(new Set(colors).size).toBe(4)
})

test("a pizza is whole while the waiter carries it, and gets less on the table while the guest eats", async () => {
  const { plan } = await loadRoom("pizzaParlor")
  const visitors = new Visitors(plan, ROOMS.pizzaParlor!)
  const { crowd, draw } = layer()
  const eating = activityEntry("eat").seconds
  let [carried, nearlyGone] = [0, 0]
  watch(visitors, 300, () => {
    draw(visitors)
    let slices = 0
    for (const walker of visitors.all) {
      const { rest, outing } = walker
      // It has yet to stay twice: at the table, and then at the counter.
      const stays = outing!.hangout.steps.slice(outing!.step + 1).filter(({ stay }) => stay)
      const { takes, puts } = currentStep(walker)?.stay ?? {}
      const isTaking = takes !== undefined || (puts !== undefined && (rest?.time ?? 0) < REACH.there) // from the counter, or onto the table
      const isBringing = !rest && !currentStep(walker)!.stay && stays.length === 2 // not on the way into the kitchen
      if (outing!.hangout.key.startsWith("wait") && (isTaking || isBringing)) {
        slices += SLICES
        carried++
      }
      if (rest?.pose !== "eat") continue
      const left = SLICES - Math.floor((rest.time / eating) * SLICES)
      slices += left
      if (left === 1) nearlyGone++
    }
    expect(drawn(crowd.prop("pizzaSlice").mesh)).toHaveLength(slices)
  })
  expect(carried).toBeGreaterThan(50)
  expect(nearlyGone).toBeGreaterThan(20)
})

test("in the Pizza Parlor, nobody walks through the round tables or stops in one, not even the waiter", async () => {
  const { plan } = await loadRoom("pizzaParlor")
  expect(plan.tables).toHaveLength(2)
  const visitors = new Visitors(plan, ROOMS.pizzaParlor!)
  const at = { x: 0, y: 0, z: 0 }
  /** What those did who were well inside the edge of a table, and at which one. */
  const inside = new Set<string>()
  watch(visitors, 1800, () => {
    for (const walker of visitors.all) {
      visitors.locate(walker, at)
      for (const [i, { x, z, radius }] of plan.tables!.entries())
        if (Math.hypot(at.x - x, at.z - z) < radius * 0.85) inside.add(`${walker.outing!.hangout.key} at table ${i}`)
    }
  })
  expect([...inside]).toEqual([])
})

test("in the School, pupils raise a flipper when asked, one answers, all clap, and a paper plane flies behind the teacher's back", async () => {
  const { plan } = await loadRoom("school")
  const visitors = new Visitors(plan, ROOMS.school!)
  const teacher = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("teach"))!
  /** What teacher and pupils were seen doing in each part of a lesson, and how many answered or threw at a time. */
  const seen = new Map<string, Set<string>>()
  const [answers, planes, leaves]: [number[], number[], number[]] = [[], [], []]
  /** Who answered or threw in each lesson. */
  const who = new Map<string, Set<Walker>>()
  const sitting = new Set<Walker>()
  const see = (part: string, pose: string) => seen.set(part, (seen.get(part) ?? new Set()).add(pose))
  watch(visitors, 1800, () => {
    const now = visitors.clock % LESSON.ends
    const parts = Object.entries(LESSON).filter(([, begins]) => begins <= now)
    const part = parts.at(-1)![0]
    const pupils = visitors.all.filter(({ rest, outing }) => rest && outing!.hangout.key.startsWith("study"))
    for (const pupil of sitting) if (!pupils.includes(pupil) && sitting.delete(pupil)) leaves.push(now)
    see(`teacher ${part}`, teacher.rest!.pose)
    for (const pupil of pupils) {
      sitting.add(pupil)
      see(part, pupil.rest!.pose)
    }
    const wereThere = pupils.some(({ rest }) => rest!.time > now - LESSON.listens + STEP)
    const doing = (pose: string) => {
      const all = pupils.filter(({ rest }) => rest!.pose === pose)
      const key = `${pose} ${Math.floor(visitors.clock / LESSON.ends)}`
      for (const each of all) who.set(key, (who.get(key) ?? new Set()).add(each))
      return all.length
    }
    if (part === "listens" && wereThere) answers.push(doing("answer"))
    if (part === "plane" && wereThere) planes.push(doing("plane"))
  })
  const poses = Object.fromEntries([...seen].map(([part, all]) => [part, [...all].toSorted().join(" ")]))
  expect(poses).toEqual({
    explains: "write",
    asks: "raise",
    listens: "answer sit",
    praises: "clap",
    writes: "write",
    plane: "plane write",
    innocent: "write",
    "teacher explains": "lecture",
    "teacher asks": "ask",
    "teacher listens": "ask",
    "teacher praises": "lecture",
    "teacher writes": "chalk",
    "teacher plane": "chalk",
    "teacher innocent": "chalk",
  })
  expect(new Set([...answers, ...planes])).toEqual(new Set([1]))
  expect([...who.values()].filter(({ size }) => size > 1)).toEqual([]) // the same one all the time
  expect(leaves.length).toBeGreaterThan(20)
  expect(Math.max(...leaves)).toBeLessThan(6.5) // right after the end of a lesson
})

test("a paper plane glides from the thrower's flipper over the class into the waste basket", async () => {
  const { plan } = await loadRoom("school")
  const visitors = new Visitors(plan, ROOMS.school!)
  const [at, bits] = [{ x: 0, y: 0, z: 0 }, new Bits(20)]
  /** How far each is from the thrower at first, how far it gets from one picture to the next, and where it was last. */
  const [starts, steps, ends]: [number[], number[], THREE.Vector3[]] = [[], [], []]
  let [overHeads, lands]: [number, number] = [Infinity, 0]
  let last: THREE.Vector3 | undefined
  for (let time = 0; time < 900; time += 1 / 30) {
    visitors.advance(1 / 30)
    const thrower = visitors.all.find(({ rest }) => rest?.pose === "plane")
    bits.clear()
    if (thrower) {
      visitors.locate(thrower, at)
      const place = { ...at, heading: thrower.heading }
      addHeld(bits, "plane", visitors.clock - currentStep(thrower)!.stay!.offset!, place)
    }
    const plane = bits.meshes.flatMap(drawn).at(-1)
    if (plane && !last) starts.push(dist(plane, { ...at, y: plane.y }))
    if (plane && last) steps.push(plane.distanceTo(last))
    if (!plane && last) ends.push(last)
    if (plane) lands = Math.max(lands, visitors.clock % LESSON.ends)
    for (const { rest, toX, toY, toZ } of visitors.all)
      if (plane && last && rest && rest.pose !== "plane" && dist(plane, { x: toX, y: 0, z: toZ }) < 0.2)
        overHeads = Math.min(overHeads, plane.y - toY)
    last = plane?.clone()
  }
  expect(ends.length).toBeGreaterThan(10)
  expect(Math.max(...starts)).toBeLessThan(0.3)
  expect(Math.max(...steps)).toBeLessThan(0.12)
  expect(overHeads).toBeGreaterThan(0.6)
  expect(lands).toBeLessThan(LESSON.innocent - 1) // it is in there, and not over it until the thrower sits still again
  const basket = new THREE.Vector3(-1, 0.21, -1.98).multiplyScalar(1.55)
  expect(Math.max(...ends.map((end) => end.distanceTo(basket)))).toBeLessThan(0.15)
})

test.each(["school", "igloo"] as const)(
  "in the %s, everybody who eats has room on the table for a pizza",
  async (room) => {
    const { plan } = await loadRoom(room)
    const pizzas = plan.spots
      .filter(({ activity }) => activity === "eat")
      .map(({ x, y, z, heading, scale }) => inFrontOf({ x, y, z }, heading, 0.3 * scale))
    const apart = pizzas.flatMap((one, i) => pizzas.slice(i + 1).map((other) => dist(one, other)))
    expect(Math.min(...apart)).toBeGreaterThan(0.3) // as far across as one is
  },
)

test("in the School, all come and go by the open door on the left, and up and down its steps with their feet on them", async () => {
  const { plan, pieces } = await loadRoom("school")
  const visitors = new Visitors(plan, ROOMS.school!)
  const surface = surfaceOf(trianglesOf("rooms/school"))
  const [doorway, at] = [-3.2 * 1.55, { x: 0, y: 0, z: 0 }]
  const wrong = new Set<string>()
  let [passes, fan] = [0, 0]
  watch(visitors, 1800, () => {
    movePieces("school", pieces, visitors.clock, visitors)
    const turned = pieces.fan!.rotation.y - fan
    if (turned < 0.02 || turned > 0.2) wrong.add("a fan that doesn't turn slowly")
    fan += turned
    const isNobodyNear = visitors.all.every(
      ({ rest, fromX, fromZ, toX, toZ }) =>
        [fromX, toX].every((x) => x > doorway + 1.3) || rest !== undefined || (fromZ < 0 && toZ < 0),
    )
    if (isNobodyNear && pieces.door!.rotation.y > 0) wrong.add("a door open for nobody")
    for (const walker of visitors.all) {
      if (walker.rest) continue
      visitors.locate(walker, at)
      if (at.x < doorway - 0.2) continue // outside
      if (at.x < doorway + 0.2) {
        passes++
        if (pieces.door!.rotation.y < 1.3) wrong.add("through a closed door")
        if (Math.abs(at.z - 1.42 * 1.55) > 0.15) wrong.add("through the wall")
      }
      if (at.z > 1.1 * 1.55 && Math.abs(at.y - surface([at.x, at.y, at.z], 0.2)) > 0.09)
        wrong.add("in or over the floor")
    }
  })
  expect([...wrong]).toEqual([])
  expect(passes).toBeGreaterThan(20)
})

test("in the Command Room, the whole table listens and answers as in a lesson, but nobody throws paper planes", async () => {
  const { plan } = await loadRoom("commandRoom")
  const visitors = new Visitors(plan, ROOMS.commandRoom!)
  const seen = new Set<string>()
  watch(visitors, 900, () => {
    for (const { rest, outing } of visitors.all)
      if (rest && /^(study|teach)/.test(outing!.hangout.key)) seen.add(rest.pose)
  })
  expect([...seen].toSorted()).toEqual(["answer", "ask", "chalk", "clap", "lecture", "raise", "sit", "write"])
})

test("a propeller lifts whoever wears it off the ground, all of it, and sets it down again", () => {
  const visitors = new Visitors(single("gadget"), { visits: [["gadget"]], headcount: [0, 1] })
  const { crowd, draw } = layer()
  const meshes = new Set(crowd.bits.meshes)
  crowd.group.traverse((each) => void (each instanceof THREE.InstancedMesh && meshes.add(each)))
  /** How high the lowest thing drawn is in each picture, and in those right after it came or before it leaves. */
  const [heights, ends]: [number[], number[]] = [[], []]
  watch(visitors, 120, () => {
    const { rest } = visitors.all[0]!
    if (rest?.pose !== "propel") return
    draw(visitors)
    const pieces = [...meshes].flatMap(drawn)
    expect(pieces).toHaveLength(5) // the penguin with its cap, and an axle with two blades
    heights.push(Math.min(...pieces.map(({ y }) => y)))
    if (rest.time < 0.5 || rest.time > rest.seconds - 0.5) ends.push(heights.at(-1)!)
  })
  expect(ends.length).toBeGreaterThan(5)
  expect(Math.max(...ends)).toBeCloseTo(0)
  expect(Math.max(...heights)).toBeGreaterThan(0.4)
})

test("in the Command Room, nobody walks through the bench in the lab, or through whoever tries out the propeller", async () => {
  const { plan } = await loadRoom("commandRoom")
  const visitors = new Visitors(plan, ROOMS.commandRoom!)
  const bench = plan.spots.filter(({ activity }) => activity === "experiment")
  const [x, z] = (["x", "z"] as const).map((axis) => bench.reduce((sum, spot) => sum + spot[axis] / bench.length, 0))
  const [sin, cos] = [Math.sin(bench[0]!.heading), Math.cos(bench[0]!.heading)]
  const at = { x: 0, y: 0, z: 0 }
  const wrong = new Set<string>()
  watch(visitors, 1800, () => {
    const flier = visitors.all.find(({ rest }) => rest?.pose === "propel")
    for (const walker of visitors.all) {
      if (walker.rest) continue
      visitors.locate(walker, at)
      // The bench stands right in front of those at it, and is wider than they are apart.
      const [ahead, aside] = [(at.x - x!) * sin + (at.z - z!) * cos, (at.x - x!) * cos - (at.z - z!) * sin]
      if (ahead > 0.35 && ahead < 0.95 && Math.abs(aside) < 0.85) wrong.add(`the bench, ${walker.outing!.hangout.key}`)
      if (flier && Math.hypot(at.x - flier.toX, at.z - flier.toZ) < 0.28) wrong.add("whoever flies")
    }
  })
  expect([...wrong]).toEqual([])
})

test("in the Mine Shack, the cart takes one guest after another into the mountain and back, and stands still for nobody", async () => {
  const { plan, pieces } = await loadRoom("mineShack")
  const visitors = new Visitors(plan, ROOMS.mineShack!)
  const { cart } = pieces
  const home = cart!.position.clone()
  const at = { x: 0, y: 0, z: 0 }
  const riders = new Set<object>()
  let [deepest, apart, strayed, fastest, askew] = [0, 0, 0, 0, 0]
  let before: THREE.Vector3 | undefined
  watch(visitors, 600, () => {
    movePieces("mineShack", pieces, visitors.clock, visitors)
    const rider = visitors.all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith("cartRide"))
    if (rider) {
      visitors.locate(rider, at)
      apart = Math.max(apart, dist(at, cart!.position))
      // Along its rails, and its rider looks the way it is turned.
      const [x, z] = [cart!.position.x - (before ?? cart!.position).x, cart!.position.z - (before ?? cart!.position).z]
      const across = x * Math.cos(cart!.rotation.y) - z * Math.sin(cart!.rotation.y)
      askew = Math.max(askew, Math.abs(across), 1 - Math.cos(rider.heading - cart!.rotation.y))
      if (rider.rest!.time > CART.inside && rider.rest!.time < CART.returns) riders.add(rider.outing!)
    } else strayed = Math.max(strayed, cart!.position.distanceTo(home))
    fastest = Math.max(fastest, cart!.position.distanceTo(before ?? cart!.position) / STEP)
    before = cart!.position.clone()
    deepest = Math.min(deepest, cart!.position.z)
  })
  expect(apart).toBeLessThan(0.1)
  expect(strayed).toBeLessThan(0.01)
  expect(askew).toBeLessThan(0.01)
  expect(fastest).toBeLessThan(2) // it never jumps
  expect(riders.size).toBeGreaterThan(5)
  expect(deepest).toBeLessThan(plan.aisle[2]!.z - 1) // behind the back wall
})

test("in the Mine Shack, miners in helmets carry amber to the box, which ends up in it", async () => {
  const { plan } = await loadRoom("mineShack")
  const visitors = new Visitors(plan, ROOMS.mineShack!)
  const { crowd, draw } = layer()
  const inBin = surfaceOf(trianglesOf("rooms/mineShack"))
  let [carried, tipped, helmets, unearned, lost, bare] = [0, 0, 0, 0, 0, 0]
  const before = new Map<object, string>()
  watch(visitors, 900, () => {
    for (const walker of visitors.all) {
      const { key, wears } = walker.outing!.hangout
      if (key !== "away" && wears !== "miner") bare++
      const last = before.get(walker) ?? key
      if (key !== last && key.startsWith("tip ") && !last.startsWith("mine ")) unearned++
      if (key !== last && last.startsWith("mine ") && !key.startsWith("tip ")) lost++
      before.set(walker, key)
    }
    const miner = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("tip "))
    if (!miner) return
    draw(visitors)
    const stay = currentStep(miner)?.stay
    if (!stay) return void carried++
    if (miner.rest && miner.rest.time > REACH.there) return // they are among the others by then
    const { x, y, z } = stay.puts!
    expect(y - inBin([x, y, z], 0.4)).toBeGreaterThan(-0.05)
    expect(y - inBin([x, y, z], 0.4)).toBeLessThan(0.1)
    if (miner.rest && miner.rest.time > REACH.there - 0.15) {
      const balls = drawn(crowd.bits.meshes[0]!)
      if (balls.some((ball) => Math.hypot(ball.x - miner.toX, ball.z - miner.toZ) < 0.15 && ball.y > 0.3)) helmets++
      const near = drawn(crowd.bits.meshes.find(({ geometry }) => geometry.type === "BoxGeometry")!)
      if (near.some((piece) => Math.hypot(piece.x - x, piece.z - z) < 0.25)) tipped++
    }
  })
  expect([unearned, lost]).toEqual([0, 0]) // whoever has dug has something to tip, and nobody else
  expect(bare).toBe(0) // all come in with a helmet on, so that none appears on a head in there
  expect(carried).toBeGreaterThan(20)
  expect(tipped).toBeGreaterThan(5)
  expect(helmets).toBeGreaterThan(5)
})

test("no room looks small because something sticks out at its right", async () => {
  for (const name of Object.keys(ROOMS) as RoomName[]) {
    const { outdoors, side } = ROOMS[name]!
    const { geometry } = (await loadRoom(name)).model
    geometry.computeBoundingBox()
    expect(outdoors?.side ?? side ?? geometry.boundingBox!.max.x, name).toBeLessThan(6.2)
  }
})

test("in the Cave Mine, all who dig wear a helmet from the trough, where they put it back before they leave", async () => {
  const { plan } = await loadRoom("caveMine")
  const visitors = new Visitors(plan, ROOMS.caveMine!)
  const [wrong, before] = [new Set<string>(), new Map<object, boolean>()]
  let [on, off] = [0, 0]
  watch(visitors, 1800, () => {
    for (const walker of visitors.all) {
      const { key, wears } = walker.outing!.hangout
      const has = wears === "digger"
      const isAtTrough = walker.rest && key.startsWith("helmet ")
      if (before.get(walker) === !has) {
        if (!isAtTrough) wrong.add(`it changes on the way to ${key}`)
        if (has) on++
        else off++
      }
      if (walker.rest && /^(shovel|hammer|winch|stash) /.test(key) && !has) wrong.add(`none at ${key}`)
      if (key === AWAY && has) wrong.add("it takes one along")
      before.set(walker, has)
    }
  })
  expect([...wrong]).toEqual([])
  expect(on).toBeGreaterThan(20)
  expect(off).toBeGreaterThan(20)
})

test("in the Cave Mine, amber that has been dug up is held up in delight and fills the cart, which takes it away", async () => {
  const { plan, pieces } = await loadRoom("caveMine")
  const visitors = new Visitors(plan, ROOMS.caveMine!)
  const cart = pieces.oreCart!
  const home = cart.position.x
  const inCart = surfaceOf(trianglesOf("rooms/caveMine", "piece_oreCart"))
  const [wrong, before] = [new Set<string>(), new Map<object, string>()]
  let [found, brought, trips, farthest, fastest] = [0, 0, 0, 0, 0]
  let [amber, last] = [visitors.oreCart!.amber, home]
  watch(visitors, 1800, () => {
    movePieces("caveMine", pieces, visitors.clock, visitors)
    for (const walker of visitors.all) {
      const { key } = walker.outing!.hangout
      const was = before.get(walker) ?? key
      if (key !== was && key.startsWith("stash ")) {
        if (/^(shovel|hammer) /.test(was)) found++
        else wrong.add(`amber from ${was}`)
        if (currentStep(walker)?.stay?.pose !== "marvel") wrong.add("no delight")
      }
      before.set(walker, key)
      const puts = currentStep(walker)?.stay?.puts
      if (!puts) continue
      if (Math.abs(cart.position.x - home) > 0.01) wrong.add("the cart is gone")
      const over = puts.y - inCart([puts.x, puts.y, puts.z], 0.4)
      if (over < -0.05 || over > 0.25) wrong.add(`it lands ${over.toFixed(2)} over the cart`)
    }
    const now = visitors.oreCart!.amber
    if (now > amber) brought += now - amber
    if (now < amber) {
      trips++
      if (cart.position.x < home + 1.5) wrong.add("it is emptied where one sees it")
    }
    amber = now
    farthest = Math.max(farthest, cart.position.x - home)
    fastest = Math.max(fastest, Math.abs(cart.position.x - last) / STEP)
    last = cart.position.x
  })
  expect([...wrong]).toEqual([])
  expect(Math.abs(found - brought)).toBeLessThan(3) // all of it but what is on its way
  expect(found).toBeGreaterThan(10)
  expect(trips).toBeGreaterThan(1)
  expect(farthest).toBeGreaterThan(1.5)
  expect(fastest).toBeLessThan(1.5) // it never jumps
})

test("in the Cave Mine, the hook goes up and down with the crank, and hangs still while nobody winds", async () => {
  const { plan, pieces } = await loadRoom("caveMine")
  const visitors = new Visitors(plan, ROOMS.caveMine!)
  const { crank, hook } = pieces
  const [low, seen] = [hook!.position.y, new Set<object>()]
  let [highest, fastest, unwound, idle, last, turned] = [0, 0, 0, 0, low, 0]
  watch(visitors, 900, () => {
    movePieces("caveMine", pieces, visitors.clock, visitors)
    const winder = visitors.all.find(({ rest }) => rest?.pose === "crank")
    if (visitors.clock <= STEP) [last, turned] = [hook!.position.y, crank!.rotation.z] // somebody may be halfway through
    const moved = Math.abs(hook!.position.y - last)
    if (moved > 0.001 && Math.abs(crank!.rotation.z - turned) < 0.01) unwound++
    if (!winder) idle = Math.max(idle, hook!.position.y - low)
    else if (hook!.position.y > low + 1) seen.add(winder.outing!)
    highest = Math.max(highest, hook!.position.y - low)
    fastest = Math.max(fastest, moved / STEP)
    last = hook!.position.y
    turned = crank!.rotation.z
  })
  expect(seen.size).toBeGreaterThan(3)
  expect(highest).toBeGreaterThan(1.2)
  expect(fastest).toBeLessThan(0.5)
  expect(unwound).toBe(0)
  expect(idle).toBeLessThan(0.05)
})

test("in the Cave Mine, a shovel stands in the earth wherever nobody digs with it, and somebody stands in the light", async () => {
  const { plan } = await loadRoom("caveMine")
  const visitors = new Visitors(plan, ROOMS.caveMine!)
  const { crowd } = layer()
  const spots = plan.spots.filter(({ activity }) => activity === "shovel")
  let [missing, basking] = [0, 0]
  watch(visitors, 300, () => {
    if (visitors.all.some(({ rest }) => rest?.pose === "gaze")) basking++
    crowd.clear()
    addRoomParts(crowd.bits, "caveMine", visitors.clock, visitors)
    crowd.show()
    const boxes = drawn(crowd.bits.meshes.find(({ geometry }) => geometry.type === "BoxGeometry")!)
    for (const { x, z } of spots) {
      const isUsed = visitors.all.some(
        ({ rest, toX, toZ }) => rest?.pose === "shovel" && Math.hypot(toX - x, toZ - z) < 0.1,
      )
      if (isUsed === boxes.some((box) => Math.hypot(box.x - x, box.z - z) < 0.6)) missing++
    }
  })
  expect(missing).toBe(0)
  expect(basking).toBeGreaterThan(100)
})

test("in the Cave Mine, no helmet, jackhammer or amber is there twice or gone, and the trough never fills up for good", async () => {
  const { plan } = await loadRoom("caveMine")
  const visitors = new Visitors(plan, ROOMS.caveMine!)
  const bits = new Bits(400)
  const spotsOf = (activity: Activity) => plan.spots.filter((spot) => spot.activity === activity).length
  const helmets = new Set<number>()
  let [wrongTools, wrongAmber, mostPuttingOn] = [0, 0, 0]
  watch(visitors, 1800, () => {
    bits.clear()
    addRoomParts(bits, "caveMine", visitors.clock, visitors)
    const colors = bits.meshes.flatMap((mesh) =>
      Array.from({ length: mesh.count }, (_, i) => {
        const color = new THREE.Color()
        mesh.getColorAt(i, color)
        return color.getHex()
      }),
    )
    const drawnIn = (color: number) => colors.filter((each) => each === color).length
    const { all, oreCart } = visitors
    helmets.add(drawnIn(0xfff3c0) + all.filter(({ outing }) => outing!.hangout.wears === "digger").length)
    const drilling = all.filter(({ rest, outing }) => rest && outing!.hangout.key.startsWith("hammer ")).length
    if (drawnIn(0xf2d21f) !== spotsOf("hammer") - drilling) wrongTools++
    if (drawnIn(0x64799b) !== oreCart!.amber) wrongAmber++
    const puttingOn = all.filter(({ rest, outing }) => {
      const { key, wears } = outing!.hangout
      return key.startsWith("helmet ") && (rest ? rest.pose === "putOn" : !wears)
    })
    mostPuttingOn = Math.max(mostPuttingOn, puttingOn.length)
  })
  expect(helmets.size).toBe(1) // as many as ever
  expect(wrongTools).toBe(0)
  expect(wrongAmber).toBe(0)
  expect(mostPuttingOn).toBeLessThan(spotsOf("helmet")) // or nobody could put one back
})

test("in the Command Room, one at a time comes and goes by the lift, with its disc under its feet all the way", async () => {
  const { plan } = await loadRoom("commandRoom")
  const [below, floor] = plan.aisle as [Point3, Point3]
  const surface = surfaceOf(trianglesOf("rooms/commandRoom"))
  expect(surface([floor.x, floor.y, floor.z], 0.1)).toBeLessThan(below.y) // the disc comes up through a hole
  const visitors = new Visitors(plan, ROOMS.commandRoom!)
  const [at, wrong] = [{ x: 0, y: 0, z: 0 }, new Set<string>()]
  const rides = { up: 0, down: 0 }
  let last = visitors.shaft!.disc
  watch(visitors, 1800, () => {
    const { disc } = visitors.shaft!
    if (Math.abs(disc - last) > 0.17) wrong.add("the disc jumps")
    if (disc > last && last === below.y) rides.up++
    if (disc < last && last === floor.y) rides.down++
    last = disc
    const inside = visitors.all.filter((walker) => {
      if (isAway(walker) || currentStep(walker)?.stay?.hidden) return false
      visitors.locate(walker, at)
      if (Math.hypot(at.x - floor.x, at.z - floor.z) > 0.3) return false
      if (Math.abs(at.y - disc) > 0.02) wrong.add("somebody isn't on the disc")
      return true
    })
    if (inside.length > 1) wrong.add("two at once")
  })
  expect([...wrong]).toEqual([])
  expect(Math.min(rides.up, rides.down)).toBeGreaterThan(20)
})

test("in the Command Room, the lift's door is open for whoever goes through, shut while the disc is down, and never jumps", async () => {
  const { plan } = await loadRoom("commandRoom")
  const [below, floor] = plan.aisle as [Point3, Point3]
  const visitors = new Visitors(plan, ROOMS.commandRoom!)
  const bits = new Bits(400)
  const [at, wrong] = [{ x: 0, y: 0, z: 0 }, new Set<string>()]
  let [last, passes] = [0, 0]
  for (let time = 0; time < 600; time += 1 / 60) {
    visitors.advance(1 / 60)
    bits.clear()
    addRoomParts(bits, "commandRoom", time, visitors)
    // Where the halves meet, the two bars that are thinner than all else there.
    const [one, other] = bits.meshes.flatMap(drawn).filter(({ y }) => y > floor.y + 0.4)
    const wide = dist(one!, other!)
    if (time > 0 && Math.abs(wide - last) > 0.15) wrong.add("it jumps")
    if (Math.abs(one!.x + other!.x - 2 * floor.x) > 0.02) wrong.add("it isn't right before the lift")
    const disc = bits.meshes.flatMap(drawn).filter((piece) => dist(piece, floor) < 0.01)
    if (Math.abs(Math.max(...disc.map(({ y }) => y)) - visitors.shaft!.disc) > 0.03) wrong.add("the disc isn't there")
    last = wide
    if (visitors.shaft!.disc < below.y + 0.2 && wide > 0.1) wrong.add("it is open over a hole")
    for (const walker of visitors.all) {
      visitors.locate(walker, at)
      if (walker.rest || Math.abs(at.y - floor.y) > 0.05 || Math.abs(dist(at, floor) - 0.6) > 0.05) continue
      passes++
      if (wide < 0.5) wrong.add("somebody walks through it")
    }
  }
  expect([...wrong]).toEqual([])
  expect(passes).toBeGreaterThan(100)
})

test("in the Command Room, all walk on its floors and decks, not in or over them", async () => {
  const { plan } = await loadRoom("commandRoom")
  const surface = surfaceOf(trianglesOf("rooms/commandRoom"))
  const isSeat = (place: Point3) => plan.spots.some((spot) => spot === place && spot.activity === "work")
  const level = stretchesIn(plan).filter(([a, b]) => Math.abs(a.y - b.y) < 0.01 && !isSeat(a) && !isSeat(b))
  const off = level.flatMap(([a, b]) =>
    Array.from({ length: 11 }, (_, i) => {
      const [x, z] = [a.x + ((b.x - a.x) * i) / 10, a.z + ((b.z - a.z) * i) / 10]
      return Math.abs(a.y - surface([x, a.y, z], 0.15))
    }),
  )
  expect(Math.max(...off)).toBeLessThan(0.03)
})

test("in the Command Room, nobody waits for the lift inside somebody else, or walks through the rail beside the steps", async () => {
  const { plan } = await loadRoom("commandRoom")
  const [, floor, before] = plan.aisle as [Point3, Point3, Point3]
  const rail = edgePointsOf("rooms/commandRoom", 0.05).filter(
    ([x, y, z]) => y > before.y + 0.1 && y < before.y + 0.4 && x > 2.7 && x < 3.2 && z < -1.2 && z > -1.7,
  )
  expect(rail.length).toBeGreaterThan(50)
  const visitors = new Visitors(plan, ROOMS.commandRoom!)
  const [at, wrong] = [{ x: 0, y: 0, z: 0 }, new Set<string>()]
  watch(visitors, 3600, () => {
    const waiting = visitors.all.filter(({ rest, progress, fromY, toX, toY, toZ }) => {
      const isBefore =
        Math.abs(fromY - before.y) < 0.01 && Math.hypot(toX - floor.x, toY - floor.y, toZ - floor.z) < 0.01
      return !rest && progress === 0 && isBefore
    })
    if (waiting.length > 1) wrong.add("two in one place")
    for (const walker of visitors.all) {
      if (walker.rest) continue
      visitors.locate(walker, at)
      if (at.y > before.y - 0.1 && rail.some(([x, , z]) => Math.hypot(x - at.x, z - at.z) < 0.14)) wrong.add("the rail")
    }
  })
  expect([...wrong]).toEqual([])
})

test("in the Command Room, the one in the cell only looks out while its guard sleeps, also in the first picture", async () => {
  const { plan } = await loadRoom("commandRoom")
  const visitors = new Visitors(plan, ROOMS.commandRoom!)
  const poseOf = (key: string) =>
    visitors.all.find(({ outing }) => outing!.hangout.key.startsWith(`${key} `))!.rest!.pose
  const now = () => `${poseOf("jailer")}, ${poseOf("prisoner")}`
  expect(now()).toBe("doze, peek")
  const [seen, naps] = [new Set<string>(), new Set<number>()]
  const guard = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("jailer "))!
  watch(visitors, 100, () => {
    seen.add(now())
    // A bubble shows for the first seconds of a stay.
    if (currentStep(guard)!.stay!.bubble && guard.rest!.time < 1) naps.add(Math.round(visitors.clock / 10))
  })
  expect([...seen].toSorted()).toEqual(["doze, peek", "doze, sway", "gasp, sway", "sit, sway"])
  expect(naps.size).toBeGreaterThan(2)
})

test("an experiment bubbles more and more, ends in a cloud, and has a flask only until then", () => {
  const { crowd, see } = guestAt("experiment")
  const { busy } = see(crowd.bits.meshes)
  expect(busy.length).toBeGreaterThan(300)
  const counts = busy.map(({ length }) => length)
  expect(new Set(counts.slice(0, 105))).toEqual(new Set([6])) // the flask, its neck and four bubbles
  expect(new Set(counts.slice(112, 138))).toEqual(new Set([5])) // the cloud
  expect(new Set(counts.slice(142, 158))).toEqual(new Set([0]))
  /** How high the highest bubble goes in some of the pictures. */
  const highest = (from: number, to: number) =>
    Math.max(
      ...busy
        .slice(from, to)
        .flat()
        .map(({ y }) => y),
    )
  expect(highest(60, 105)).toBeGreaterThan(highest(0, 30) + 0.03)
})

/** How far to either side the opening of the Theater's stage goes, and the room behind it. */
const [OPENING, BEHIND_IT] = [2.4 * 1.55, 3.1 * 1.55]

/** Where both halves of the curtain begin and end after so many seconds. */
function curtainOf(pieces: Pieces, time: number) {
  movePieces("theater", pieces, time, { all: [], lounge: undefined })
  return ["curtainLeft", "curtainRight"].map((name) => {
    pieces[name]!.updateMatrixWorld()
    const { min, max } = new THREE.Box3().setFromObject(pieces[name]!)
    return [min.x, max.x] as const
  }) as [readonly [number, number], readonly [number, number]]
}

test("the curtain of the Theater leaves no gap when it is closed, not even before the cloth on the boards, and shows most of the stage when it is open", async () => {
  const { pieces } = await loadRoom("theater")
  /** How far the cloth of the set on show comes out before the curtain. */
  const clothAhead = () => {
    const cloth = pieces[pieces.coast!.visible ? "coastCloth" : "woodsCloth"]!
    cloth.updateMatrixWorld()
    const [front, curtain] = [cloth, pieces.curtainLeft!].map((piece) => new THREE.Box3().setFromObject(piece).max.z)
    return front! - curtain!
  }
  const times = Array.from({ length: 2 * PLAY.ends }, (_, time) => time)
  const [closed, open] = [0, 1].map((apart) => times.filter((time) => curtainAt(time) === apart))
  expect(closed!.length).toBeGreaterThan(5)
  for (const time of closed!) {
    const [left, right] = curtainOf(pieces, time)
    expect([left[0] < -OPENING, left[1] >= right[0], right[1] > OPENING]).toEqual([true, true, true])
    expect(clothAhead()).toBeLessThan(0)
  }
  for (const time of open!) {
    const [left, right] = curtainOf(pieces, time)
    expect((right[0] - left[1]) / (2 * OPENING)).toBeGreaterThan(0.9)
    expect(clothAhead()).toBeGreaterThan(0.4)
  }
})

test("in the Theater, the set only changes behind the closed curtain, and the sun is down while the snowman sneaks", async () => {
  const { pieces } = await loadRoom("theater")
  const sets = new Set<string>()
  const suns: Partial<Record<string, number>> = {}
  /** How far the curtain was open whenever the set changed. */
  const open: number[] = []
  let last = ""
  for (let time = 0; time < 3 * PLAY.ends; time += 0.1) {
    movePieces("theater", pieces, time, { all: [], lounge: undefined })
    const set = ["coast", "woods", "sun", "moon"].filter((name) => pieces[name]!.visible).join()
    if (last && set !== last) open.push(curtainAt(time))
    sets.add((last = set))
    const { pose } = actorAt("snowman", playAt(time).now)
    if (time > 25) suns[pose] = Math.max(suns[pose] ?? -9, playAt(time).now < 20 ? -9 : pieces.sun!.position.y)
  }
  expect(sets).toEqual(new Set(["coast,sun", "woods,moon"]))
  expect(Math.max(...open)).toBeLessThan(0.04)
  expect(suns.sneak).toBeLessThan(suns.dance! - 1)
})

test("at Christmas, every play at the Theater is in the town, under the moon", async () => {
  const { pieces } = await loadRoom("theater")
  pieces.town = pieces.townCloth = new THREE.Mesh() // as from the model of its decorations
  for (let time = 0; time < 2 * PLAY.ends; time++) {
    movePieces("theater", pieces, time, { all: [], lounge: undefined })
    const shown = ["coast", "coastCloth", "sun", "boat", "woods", "woodsCloth", "town", "moon"]
    expect(shown.filter((name) => pieces[name]!.visible)).toEqual(["town", "moon"])
  }
})

test("in the Theater, the pianist plays while the snowman moves, and the lights change when a guest throws their lever", async () => {
  const { plan, pieces } = await loadRoom("theater")
  const visitors = new Visitors(plan, ROOMS.theater!)
  const doing = (kind: string) => visitors.all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith(kind))
  const beams = new Set<string>()
  const wrong = new Set<string>()
  watch(visitors, 8 * PLAY.ends, () => {
    movePieces("theater", pieces, visitors.clock, visitors)
    const { now } = playAt(visitors.clock)
    const lit = ["beamsWarm", "beamsBlue", "beamsRose"].filter((name) => pieces[name]!.visible)
    if (lit.length !== (curtainAt(visitors.clock) > 0.5 ? 1 : 0)) wrong.add("not one color")
    const lever = pieces.lever!.rotation.x < 0 ? "away" : "back"
    if (doing("lights") && now > PLAY.sneaks && now < PLAY.scares) beams.add(`${lit[0]} ${lever}`)
    const isSneaking = actorAt("snowman", now).pose === "sneak"
    if (now > PLAY.sneaks && now < PLAY.scares && (doing("pianist")!.rest!.pose === "piano") !== isSneaking)
      wrong.add("music while the snowman stands still, or none")
  })
  expect([...wrong]).toEqual([])
  expect(beams).toEqual(new Set(["beamsBlue away", "beamsRose back"]))
})

test("in the Theater, all come and go by the open door on the left, which is closed otherwise", async () => {
  const { plan, pieces } = await loadRoom("theater")
  const visitors = new Visitors(plan, ROOMS.theater!)
  const [doorway, at] = [-3.2 * 1.55, { x: 0, y: 0, z: 0 }]
  const wrong = new Set<string>()
  let [passes, closed] = [0, 0]
  watch(visitors, 1800, () => {
    movePieces("theater", pieces, visitors.clock, visitors)
    if (pieces.door!.rotation.y === 0) closed++
    for (const walker of visitors.all) {
      if (walker.rest) continue
      visitors.locate(walker, at)
      if (Math.abs(at.x - doorway) > 0.2) continue
      passes++
      if (pieces.door!.rotation.y < 1.3) wrong.add("through a closed door")
      if (Math.abs(at.z - 0.94 * 1.55) > 0.15) wrong.add("through the wall")
    }
  })
  expect([...wrong]).toEqual([])
  expect(passes).toBeGreaterThan(20)
  expect(closed).toBeGreaterThan(100)
  // It is closed as somebody sets out from where they wait outside, or it would jump open.
  for (const walker of visitors.all.filter(isAway)) {
    movePieces("theater", pieces, 0, { all: [{ ...walker, rest: undefined }], lounge: undefined })
    expect(pieces.door!.rotation.y).toBe(0)
  }
})

test("the snowman's costume goes along when it bows", async () => {
  const { plan } = await loadRoom("theater")
  const visitors = new Visitors(plan, ROOMS.theater!)
  const snowman = visitors.all.find(({ outing }) => outing!.hangout.wears === "snowman")!
  const { crowd, draw } = layer()
  /** How far in front of it the top of its hat is, by what it is doing. */
  const ahead: Partial<Record<string, number>> = {}
  watch(visitors, PLAY.closes, () => {
    draw(visitors)
    const hat = crowd.bits.meshes.flatMap(drawn).toSorted((a, b) => b.y - a.y)[0]!
    const { pose } = snowman.rest!
    ahead[pose] = Math.max(ahead[pose] ?? -1, hat.z - snowman.toZ)
  })
  expect(ahead.bow).toBeGreaterThan(0.15)
  expect(ahead.stand).toBeLessThan(0.05)
})

test("in the Theater, actors are always behind the opening of the stage, out of sight when it opens, and never jump from place to place", async () => {
  const { plan } = await loadRoom("theater")
  const visitors = new Visitors(plan, ROOMS.theater!)
  const actors = visitors.all.filter(({ outing }) => /^(act|snowman)/.test(outing!.hangout.key))
  expect(actors).toHaveLength(3)
  const last = new Map<Walker, number>()
  /** What each was seen doing, the farthest any went in one picture, and how near two came to each other. */
  const seen = actors.map(() => new Set<string>())
  const across: number[] = []
  let [farthest, nearest, nearestToMiddle] = [0, Infinity, Infinity]
  watch(visitors, 2 * PLAY.ends, () => {
    for (const [i, actor] of actors.entries()) {
      seen[i]!.add(actor.rest!.pose)
      farthest = Math.max(farthest, Math.abs(actor.toX - (last.get(actor) ?? actor.toX)))
      last.set(actor, actor.toX)
    }
    const places = actors.map(({ toX }) => toX).toSorted((a, b) => a - b)
    nearest = Math.min(nearest, places[1]! - places[0]!, places[2]! - places[1]!)
    across.push(...places)
    if (playAt(visitors.clock).now < PLAY.walks)
      nearestToMiddle = Math.min(nearestToMiddle, ...places.map((x) => Math.abs(x)))
  })
  expect(Math.max(...across.map((x) => Math.abs(x)))).toBeLessThan(BEHIND_IT - 0.15)
  expect(nearestToMiddle).toBeGreaterThan(OPENING)
  expect(farthest / STEP).toBeLessThan(2) // tiles a second
  expect(nearest).toBeGreaterThan(0.35)
  for (const poses of seen) for (const pose of ["rejoice", "dance", "bow", "walk"]) expect(poses).toContain(pose)
  expect(seen.filter((poses) => poses.has("sneak"))).toHaveLength(1)
})

test("in the Theater, the snowman never moves while a friend looks round", () => {
  const looks = new Set<number>()
  for (let now = PLAY.sneaks; now < PLAY.scares - 0.05; now += 0.05) {
    const [snowman, next] = [actorAt("snowman", now), actorAt("snowman", now + 0.05)]
    const isMoving = snowman.pose !== "stand" || next.x !== snowman.x
    const isLooking = actorAt("first", now).heading !== 0
    expect(isLooking && isMoving).toBe(false)
    if (isLooking) looks.add(snowman.x)
  }
  expect(looks.size).toBe(3) // each time it is nearer
})

test("in the Theater, those who watch are startled, clap in the end, and leave while the curtain is closed", async () => {
  const { plan } = await loadRoom("theater")
  const visitors = new Visitors(plan, ROOMS.theater!)
  const [seen, watching] = [new Map<string, Set<string>>(), new Set<Walker>()]
  /** How far the curtain was open whenever somebody got up. */
  const open: number[] = []
  const actor = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("snowman"))
  watch(visitors, 10 * PLAY.ends, () => {
    const audience = visitors.all.filter(({ rest, outing }) => rest && outing!.hangout.key.startsWith("watch"))
    for (const guest of watching)
      if (!audience.includes(guest) && watching.delete(guest)) open.push(curtainAt(visitors.clock))
    for (const guest of audience) {
      watching.add(guest)
      seen.set(actor!.rest!.pose, (seen.get(actor!.rest!.pose) ?? new Set()).add(guest.rest!.pose))
    }
  })
  expect(seen.get("bow")).toEqual(new Set(["clap"]))
  expect(seen.get("sneak")).toEqual(new Set(["sit"]))
  expect(seen.get("rejoice")).toEqual(new Set(["gasp"]))
  expect(open.length).toBeGreaterThan(20)
  expect(Math.max(...open)).toBe(0)
})

test("in the Gift Shop, one model at a time walks the runway, in something else each time, and changes behind the wall", async () => {
  const { plan } = await loadRoom("giftShop")
  const visitors = new Visitors(plan, ROOMS.giftShop!)
  const models = visitors.all.filter(({ outing }) => outing!.hangout.key.startsWith("model"))
  expect(models).toHaveLength(3)
  const star = plan.spots.find(({ activity }) => activity === "model")!
  /** The inside of the back wall. */
  const wall = (-4.4 / 2) * star.scale
  const last = new Map<Walker, { z: number; wears: string | undefined }>()
  const outfits = models.map(() => new Set<string | undefined>())
  let [most, farthest, onStar] = [0, 0, 0]
  const changes: number[] = []
  watch(visitors, 15 * TURN.ends, () => {
    most = Math.max(most, models.filter(({ toZ }) => toZ > wall).length)
    onStar += models.filter(({ toZ }) => toZ === star.z).length > 0 ? 1 : 0
    for (const [i, walker] of models.entries()) {
      const before = last.get(walker)
      const { wears } = walker.outing!.hangout
      outfits[i]!.add(wears)
      if (before) farthest = Math.max(farthest, Math.abs(walker.toZ - before.z))
      if (before && before.wears !== wears) changes.push(walker.toZ)
      last.set(walker, { z: walker.toZ, wears })
    }
  })
  expect(most).toBe(1)
  expect(farthest / STEP).toBeLessThan(1.3) // tiles a second
  expect((onStar * STEP) / (15 * TURN.ends)).toBeGreaterThan(0.3)
  for (const worn of outfits) expect(worn.size).toBe(OUTFITS.length)
  expect(Math.max(...changes)).toBeLessThan(wall - 0.2)
})

test("in the Gift Shop, each model turns once around, waves and bows deep on the star, and is hidden behind the wall", async () => {
  const { plan } = await loadRoom("giftShop")
  const visitors = new Visitors(plan, ROOMS.giftShop!)
  const models = visitors.all.filter(({ outing }) => outing!.hangout.key.startsWith("model"))
  const star = plan.spots.find(({ activity }) => activity === "model")!
  const stance = { ...STANDING }
  for (const walker of models) {
    // Beginning on its way to the star, so that each is seen from the start of its turn to the end.
    while (walker.rest!.pose !== "walk" || walker.heading !== 0) visitors.advance(STEP)
    const most = { turn: 0, wave: 0, bow: 0 }
    let first: number | undefined
    let wrong = 0
    watch(visitors, TURN.ends - 1, () => {
      const { stay } = currentStep(walker)!
      const { pose } = walker.rest!
      POSES[pose](visitors.clock - stay!.offset!, Object.assign(stance, STANDING))
      if (pose === "twirl") first ??= stance.turn
      most.turn = Math.max(most.turn, stance.turn)
      if (pose === "wave") most.wave += stance.leftOut > 1 ? STEP : 0
      most.bow = Math.max(most.bow, stance.bow)
      const behind = -walker.toZ / star.scale - 2.2 // the front of the wall
      if (stay!.hidden ? behind < 0.45 : behind > 0.5) wrong++
    })
    expect(wrong).toBe(0)
    expect(first).toBeLessThan(0.4)
    expect(most.turn).toBeGreaterThan(Math.PI * 2 - 0.4)
    expect(most.turn).toBeLessThan(Math.PI * 2 + 0.1)
    expect(most.wave).toBeGreaterThan(1.2)
    expect(most.bow).toBeGreaterThan(0.45)
  }
})

/** Goes on in the Gift Shop, where guests do only these things, and looks at what of it is drawn by the game. */
async function watchGiftShop(
  seconds: number,
  visits: Activity[][],
  look: (visitors: Visitors, pieces: { at: THREE.Vector3; form: string; color: number }[], plan: RoomPlan) => void,
) {
  const { plan } = await loadRoom("giftShop")
  const visitors = new Visitors(plan, { ...ROOMS.giftShop!, visits })
  const bits = new Bits(100)
  const color = new THREE.Color()
  watch(visitors, seconds, () => {
    bits.clear()
    addRoomParts(bits, "giftShop", visitors.clock, visitors)
    bits.show()
    const pieces = bits.meshes.flatMap((mesh) =>
      drawn(mesh).map((at, i) => {
        mesh.getColorAt(i, color)
        return { at, form: mesh.geometry.type, color: color.getHex() }
      }),
    )
    look(visitors, pieces, plan)
  })
}

const isPurple = ({ color }: { color: number }) => color === 0x7a5096 || color === 0x64407e

test("in the Gift Shop, the curtain parts for each model that goes through it, and is closed otherwise", async () => {
  const seen = { through: 0, closed: 0, wrong: 0 }
  await watchGiftShop(4 * TURN.ends, [["browse"]], (visitors, pieces, plan) => {
    const star = plan.spots.find(({ activity }) => activity === "model")!
    const cloth = pieces.filter((piece) => isPurple(piece) && Math.abs(piece.at.x - star.x) < 0.6)
    const nearest = Math.min(...cloth.map(({ at }) => Math.abs(at.x - star.x)))
    const models = visitors.all.filter(({ outing }) => outing!.hangout.key.startsWith("model"))
    const far = Math.min(...models.map(({ toZ }) => Math.abs(toZ - cloth[0]!.at.z)))
    const isSeen = models.some((walker) => !currentStep(walker)!.stay!.hidden)
    if (far < 0.25) seen.through++
    if (!isSeen || far > 0.8) seen.closed++
    if (far < 0.25 ? nearest < 0.2 : (!isSeen || far > 0.8) && nearest > 0.06) seen.wrong++
  })
  expect(seen.through).toBeGreaterThan(10)
  expect(seen.closed).toBeGreaterThan(100)
  expect(seen.wrong).toBe(0)
})

test("in the Gift Shop, whoever goes into the changing room comes out in something else, and nobody sees it change", async () => {
  const wore = new Map<Walker, string | undefined>()
  /** How far the curtain reaches whenever somebody walks in or out, changes in there, and does so just then. */
  const [passing, inside, changing]: [number[], number[], number[]] = [[], [], []]
  const worn = new Set<string>()
  const at = { x: 0, y: 0, z: 0 }
  await watchGiftShop(900, [["tryOn", "order"]], (visitors, pieces, plan) => {
    const spot = plan.spots.find(({ activity }) => activity === "tryOn")!
    const folds = pieces.filter((piece) => isPurple(piece) && dist(piece.at, { ...spot, y: piece.at.y }) < 2)
    const reach = Math.max(...folds.map((one) => Math.max(...folds.map((other) => one.at.distanceTo(other.at)))))
    const middle = { x: -1.92 * spot.scale, z: -1.59 * spot.scale }
    let isPassing = false
    for (const walker of visitors.all) {
      const { rest, outing } = walker
      visitors.locate(walker, at)
      if (!rest && Math.hypot(at.x - middle.x, at.z - middle.z) < 0.4) isPassing = true
      const { wears } = outing!.hangout
      if (rest && outing!.hangout.key.startsWith("tryOn")) {
        if (rest.time > 1) inside.push(reach)
        if (wears && !wore.get(walker)) {
          changing.push(reach)
          worn.add(wears)
        }
      }
      wore.set(walker, wears)
    }
    if (isPassing) passing.push(reach)
  })
  expect(changing.length).toBeGreaterThan(10)
  expect(worn.size).toBeGreaterThan(1)
  expect(passing.length).toBeGreaterThan(20)
  expect(Math.max(...passing)).toBeLessThan(0.45)
  expect(Math.min(...changing)).toBeGreaterThan(0.9)
  expect(inside.filter((reach) => reach < 0.9).length / inside.length).toBeLessThan(0.1) // while others come to look at clothes
})

test("in the Gift Shop, the chest opens for whoever looks in, shines, and is closed for everybody else", async () => {
  const [open, shut]: [number[], number[]] = [[], []]
  const shines = { open: new Set<boolean>(), shut: new Set<boolean>() }
  let back = Infinity
  await watchGiftShop(300, [["treasure", "browse"]], (visitors, pieces, plan) => {
    const spot = plan.spots.find(({ activity }) => activity === "treasure")!
    const lock = pieces.find(
      ({ form, color, at }) => form === "SphereGeometry" && color === 0xcf9a1a && dist(at, spot) < 1.5,
    )!
    const isShining = pieces.some(({ form }) => form === "CircleGeometry")
    const seeker = visitors.all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith("treasure"))
    if (!seeker) {
      shut.push(lock.at.y)
      shines.shut.add(isShining)
    } else if (seeker.rest!.time > LID.open && seeker.rest!.time < LID.closes) {
      open.push(lock.at.y)
      shines.open.add(isShining)
      const lid = pieces.filter(({ color, at }) => (color === 0xa83038 || color === 0xcf9a1a) && dist(at, spot) < 1.5)
      back = Math.min(back, ...lid.map(({ at }) => at.z / spot.scale))
    }
  })
  expect(open.length).toBeGreaterThan(100)
  expect(shut.length).toBeGreaterThan(100)
  expect(Math.max(...shut)).toBeLessThan(0.3)
  expect(Math.max(...shut) - Math.min(...shut)).toBeLessThan(0.01)
  expect(Math.min(...open)).toBeGreaterThan(0.6)
  expect(shines).toEqual({ open: new Set([true]), shut: new Set([false]) })
  expect(back).toBeGreaterThan(-0.06) // the top of the till begins at -0.085, and the lid is thick
})

test("in the Gift Shop, the jewels on the till turn around once for whoever stands before them, and rest otherwise", async () => {
  const [turned, still] = [new Set<number>(), new Set<number>()]
  await watchGiftShop(300, [["order", "browse"]], (visitors, pieces, plan) => {
    const [near] = plan.spots.filter(({ activity }) => activity === "order").toSorted((a, b) => b.z - a.z)
    const pearl = pieces.find(({ color }) => color === 0xf8f4ea)!.at
    const angle = Math.round(Math.atan2(pearl.x - 2.35 * near!.scale, pearl.z + 0.33 * near!.scale) * 4)
    const isLooking = visitors.all.some(({ rest, toX, toZ }) => rest && toX === near!.x && toZ === near!.z)
    ;(isLooking ? turned : still).add(angle)
  })
  expect(still.size).toBe(1)
  expect(turned.size).toBeGreaterThan(15) // of the 25 around it
})

test("in the Gift Shop's first picture, one model waves from the star and the others are out of sight", async () => {
  const { plan } = await loadRoom("giftShop")
  const visitors = new Visitors(plan, ROOMS.giftShop!)
  const models = visitors.all.filter(({ outing }) => outing!.hangout.key.startsWith("model"))
  const states = models.map((walker) => (currentStep(walker)!.stay!.hidden ? "hidden" : walker.rest!.pose))
  expect(states).toEqual(["wave", "hidden", "hidden"])
})

test("in the Gift Shop, those on the poufs clap for whoever waves and bows", async () => {
  const { plan } = await loadRoom("giftShop")
  const visitors = new Visitors(plan, ROOMS.giftShop!)
  const seen = new Set<string>()
  watch(visitors, 300, () => {
    const isShowing = visitors.all.some(
      ({ rest, outing }) => outing!.hangout.key.startsWith("model") && /wave|bow/.test(rest!.pose),
    )
    for (const { rest, outing } of visitors.all)
      if (rest && outing!.hangout.key.startsWith("watch")) seen.add(`${rest.pose} ${isShowing}`)
  })
  expect(seen).toEqual(new Set(["clap true", "sit false"]))
})

test("a camera flashes for a moment, and at most once in four seconds", () => {
  const flashes: number[] = []
  let wasOn = false
  for (let time = 0; time < 60; time += 1 / 60) {
    const bits = new Bits(20)
    addHeld(bits, "photo", time, { x: 0, y: 0, z: 0, heading: 0 })
    const isOn = bits.meshes.flatMap(drawn).length > 3 // more than the camera itself
    if (isOn && !wasOn) flashes.push(time)
    wasOn = isOn
  }
  expect(flashes.length).toBeGreaterThan(10)
  for (const [i, time] of flashes.slice(1).entries()) expect(time - flashes[i]!).toBeGreaterThan(4)
})

test.each([
  ["giftShop", "style"],
  ["spa", "shampoo"],
] as const)("in the %s, whoever does hair is at it only while somebody sits there for that", async (room, does) => {
  const { plan } = await loadRoom(room)
  const visitors = new Visitors(plan, ROOMS[room]!)
  const doing = (activity: string) =>
    visitors.all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith(`${activity} `))
  const seen = new Set<string>()
  watch(visitors, 900, () => seen.add(`${doing(does)!.rest!.pose} ${doing("salon") ? "somebody" : "nobody"}`))
  expect(seen).toEqual(new Set([`${does} somebody`, "stand nobody"]))
})

test.each([
  "spa",
  "igloo",
  "hotel",
  "mall",
  "petShop",
  "coffeeShop",
  "danceLounge",
  "sportShop",
  "skiLodge",
  "phoneOffice",
  "nightClub",
  "bookRoom",
  "lighthouse",
  "giftShop",
  "undergroundPool",
  "boilerRoom",
  "beacon",
  "pizzaParlor",
  "surfShop",
  "commandRoom",
  "mineShack",
  "caveMine",
  "rooftop",
  "attic",
  "school",
  "theater",
  "ship",
] as const)("in the %s, nobody walks through anybody who is busy", async (room) => {
  const { plan } = await loadRoom(room)
  const visitors = new Visitors(plan, ROOMS[room]!)
  const [at, other] = [
    { x: 0, y: 0, z: 0 },
    { x: 0, y: 0, z: 0 },
  ]
  const wrong = new Set<string>()
  watch(visitors, 1800, () => {
    const busy = visitors.all.filter((walker) => walker.rest && !currentStep(walker)?.stay?.hidden)
    for (const walker of visitors.all) {
      if (walker.rest) continue
      visitors.locate(walker, at)
      for (const each of busy) {
        visitors.locate(each, other)
        const isOnOneFloor = Math.abs(at.y - other.y) < 0.7
        if (isOnOneFloor && Math.hypot(at.x - other.x, at.z - other.z) < 0.27) wrong.add(each.outing!.hangout.key)
      }
    }
  })
  expect([...wrong]).toEqual([])
})

test("in the Spa, the whole class does the same exercise at the same moment as whoever leads it", async () => {
  const { plan } = await loadRoom("spa")
  const visitors = new Visitors(plan, ROOMS.spa!)
  let together = 0
  watch(visitors, 600, () => {
    const all = visitors.all.filter(({ rest }) => rest?.pose === "aerobics")
    expect(all.some(({ outing }) => outing!.hangout.key.startsWith("lead"))).toBe(true)
    expect(new Set(all.map((walker) => currentStep(walker)!.stay!.offset))).toEqual(new Set([0]))
    if (all.length > 2) together += STEP
  })
  expect(together).toBeGreaterThan(200)
})

test("whoever runs on a treadmill is on it while running, slides off to the floor behind it, and gets up there", () => {
  const visitors = new Visitors(single("sprint"), { visits: [["sprint"]], headcount: [0, 1] })
  const { crowd, draw } = layer()
  const meshes = new Set<THREE.InstancedMesh>()
  crowd.group.traverse((each) => void (each instanceof THREE.InstancedMesh && meshes.add(each)))
  /** How far behind its place it is drawn, and how high, by how long it has been at it. */
  const seen: { time: number; back: number; y: number }[] = []
  const at = { x: 0, y: 0, z: 0 }
  watch(visitors, 60, () => {
    const [runner] = visitors.all
    if (runner!.rest?.pose !== "sprint") return
    draw(visitors)
    const [{ y, z } = new THREE.Vector3()] = [...meshes].flatMap(drawn)
    visitors.locate(runner!, at)
    seen.push({ time: runner!.rest.time % SPRINT.ends, back: at.z - z, y })
  })
  for (const { back } of seen.filter(({ time }) => time < SPRINT.slips)) expect(back).toBeCloseTo(0)
  const down = seen.filter(({ time }) => time > SPRINT.getsUp && time < SPRINT.returns)
  expect(down.length).toBeGreaterThan(10)
  for (const { back, y } of down) {
    expect(back).toBeGreaterThan(0.9)
    expect(y).toBeCloseTo(-0.17) // as much as a belt is over the floor
  }
  // It never jumps, not even to where it leaves from.
  const farthest = Math.max(...seen.slice(1).map(({ back }, i) => Math.abs(back - seen[i]!.back)))
  expect(farthest / STEP).toBeLessThan(1.5) // tiles a second
})

test("in the Spa, nobody walks through a treadmill or through whoever lies behind one", async () => {
  const { plan } = await loadRoom("spa")
  const visitors = new Visitors(plan, ROOMS.spa!)
  const belts = plan.spots.filter(({ activity }) => activity === "sprint")
  const at = { x: 0, y: 0, z: 0 }
  const wrong = new Set<string>()
  watch(visitors, 1800, () => {
    for (const walker of visitors.all) {
      if (walker.rest) continue
      visitors.locate(walker, at)
      const { fromX, fromZ, toX, toZ, outing } = walker
      for (const { x, z } of belts) {
        const back = at.z - z
        const isOnIt = Math.abs(at.x - x) < 0.25 && back > -0.75 && back < 1.15
        // Those who climb onto it, or off, do so at the back.
        const isClimbing = (fromX === x && fromZ === z) || (toX === x && toZ === z)
        if (isOnIt && !(isClimbing && back > -0.05)) wrong.add(outing!.hangout.key)
      }
    }
  })
  expect([...wrong]).toEqual([])
})

test("in the Igloo, all on the sofa laugh at the same moment, and all on the rug dance in step", async () => {
  const { plan } = await loadRoom("igloo")
  const visitors = new Visitors(plan, ROOMS.igloo!)
  let [laughing, dancing] = [0, 0]
  watch(visitors, 600, () => {
    for (const pose of ["laugh", "dance"] as const) {
      const all = visitors.all.filter(({ rest }) => rest?.pose === pose)
      if (all.length < 2) continue
      expect(new Set(all.map((walker) => currentStep(walker)!.stay!.offset))).toEqual(new Set([0]))
      if (pose === "laugh") laughing += STEP
      else dancing += STEP
    }
  })
  expect(Math.min(laughing, dancing)).toBeGreaterThan(50)
})

test("in the Igloo, there is always somebody again who cooks, naps, reads or does whatever else there is to do", async () => {
  const { plan } = await loadRoom("igloo")
  const visitors = new Visitors(plan, ROOMS.igloo!)
  const done = new Set<string>()
  watch(visitors, 1800, () => {
    for (const { rest, outing } of visitors.all) if (rest) done.add(outing!.hangout.key.split(" ")[0]!)
  })
  for (const { activity } of plan.spots) expect(done).toContain(activity)
})

test("in the Igloo, the sticks of whoever drums reach the drums", async () => {
  const { plan } = await loadRoom("igloo")
  const drummer = plan.spots.find(({ activity }) => activity === "drum")!
  const isSolid = solidsOf("rooms/igloo")
  const reaches = Array.from({ length: 40 }, (_, i) => i / 10).filter((time) => {
    const bits = new Bits(4)
    addDrumsticks(bits, drummer, time)
    const sticks = bits.meshes.find(({ count }) => count > 0)!
    return [0, 1].some((i) => {
      const matrix = new THREE.Matrix4()
      sticks.getMatrixAt(i, matrix)
      return [1, 1.15, 1.3].some((along) => isSolid(new THREE.Vector3(0, along, 0).applyMatrix4(matrix).toArray()))
    })
  })
  expect(reaches.length).toBeGreaterThan(10)
})

test("in the Igloo, nobody walks through the table", async () => {
  const { plan } = await loadRoom("igloo")
  const visitors = new Visitors(plan, ROOMS.igloo!)
  const { x, z, radius } = plan.tables![0]!
  const at = { x: 0, y: 0, z: 0 }
  const wrong = new Set<string>()
  watch(visitors, 1800, () => {
    for (const walker of visitors.all) {
      if (walker.rest) continue
      visitors.locate(walker, at)
      if (Math.hypot(at.x - x, at.z - z) < radius + 0.03) wrong.add(walker.outing!.hangout.key)
    }
  })
  expect([...wrong]).toEqual([])
})

test("in the Igloo, the door opens for whoever comes or goes, and the fridge for whoever looks in", async () => {
  const { plan, pieces } = await loadRoom("igloo")
  const visitors = new Visitors(plan, { ...ROOMS.igloo!, visits: [["fridge", "dance"]] })
  const at = { x: 0, y: 0, z: 0 }
  const wrong = new Set<string>()
  const hinge = pieces.door!.position.clone().setY(0)
  const { max, min } = new THREE.Box3().setFromObject(pieces.door!)
  const edge = new THREE.Vector3(max.x, 0, min.z).sub(hinge) // farthest from the hinge while it is shut
  const doorway = hinge.clone().addScaledVector(edge, 0.5)
  movePieces("igloo", pieces, visitors.clock, visitors)
  let [passes, looks, closest, last, most] = [0, 0, Infinity, pieces.fridge!.rotation.y, 0]
  watch(visitors, 600, () => {
    movePieces("igloo", pieces, visitors.clock, visitors)
    const leaf = new THREE.Line3(hinge, edge.clone().applyEuler(pieces.door!.rotation).add(hinge))
    most = Math.max(most, Math.abs(pieces.fridge!.rotation.y - last))
    last = pieces.fridge!.rotation.y
    const [door, fridge] = [pieces.door!.rotation.y, pieces.fridge!.rotation.y]
    const looking = visitors.all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith("fridge"))?.rest
    if (looking && looking.time > LID.open && looking.time < LID.closes) {
      looks++
      if (fridge > -1.5) wrong.add("into a closed fridge")
    } else if (!looking && fridge !== 0) wrong.add("a fridge open for nobody")
    let nearest = Infinity
    for (const walker of visitors.all) {
      if (walker.rest) continue
      visitors.locate(walker, at)
      nearest = Math.min(nearest, dist(at, doorway))
      closest = Math.min(closest, fromDoor(at, leaf))
    }
    if (nearest < 0.3) {
      passes++
      if (door < 1) wrong.add("through a closed door")
    }
    if (nearest > 2 && door !== 0) wrong.add("a door open for nobody")
  })
  expect([...wrong]).toEqual([])
  expect(Math.min(passes, looks)).toBeGreaterThan(50)
  expect(closest).toBeGreaterThan(0.17) // nobody is hit by the door
  expect(most).toBeLessThan(0.5) // the fridge never jumps
})

test("in the Igloo, the pet is petted in its basket, from the first picture on", async () => {
  const { plan } = await loadRoom("igloo")
  const [home] = plan.pets
  const rooms = Array.from({ length: 20 }, () => new Visitors(plan, ROOMS.igloo!))
  let petted = 0
  for (const visitors of rooms) {
    const look = () => {
      if (!visitors.all.some(({ rest }) => rest?.pose === "pet")) return
      const { x, y, z } = [...visitors.residents.values()][0]!
      petted++
      expect(Math.hypot(x - home!.x, y - home!.y, z - home!.z)).toBeLessThan(0.12)
    }
    look()
    watch(visitors, 60, look)
  }
  expect(petted).toBeGreaterThan(500)
})

test("in the Pet Shop's first picture, no pet that somebody pets hangs in the air", async () => {
  const { plan } = await loadRoom("petShop")
  /** How far over the feet of whoever pets it each one is. */
  const heights: number[] = []
  for (let i = 0; i < 800; i++)
    for (const { rest, pet, toY } of new Visitors(plan, ROOMS.petShop!).all)
      if (rest?.pose === "pet" && pet) heights.push(pet.y - toY)
  expect(heights.length).toBeGreaterThan(200)
  expect(Math.max(...heights)).toBeLessThan(0.035)
})

test("in the Hotel, the bellhop takes luggage to the lift and the empty trolley back, over and over", async () => {
  const { plan } = await loadRoom("hotel")
  const visitors = new Visitors(plan, ROOMS.hotel!)
  const bellhop = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("bellhop"))!
  const seen: string[] = []
  const { crowd, draw } = layer()
  const at = new THREE.Vector3()
  /** How many pieces are drawn of its trolley, luggage, cap and buttons. */
  const pieces = { luggage: new Set<number>(), trolley: new Set<number>() }
  watch(visitors, 300, () => {
    if (!bellhop.rest && bellhop.length < 0.02) return // it has just stopped, or sets off
    draw(visitors)
    visitors.locate(bellhop, at)
    const near = crowd.bits.meshes.flatMap(drawn).filter((piece) => piece.distanceTo(at) < 0.95)
    pieces[currentStep(bellhop)!.gear as "luggage" | "trolley"].add(near.length)
    const isAtLift = Math.hypot(bellhop.toX - plan.lift!.x, bellhop.toZ - plan.lift!.z) < 0.01
    const now = `${currentStep(bellhop)!.gear} ${bellhop.rest ? (isAtLift ? "at the lift" : "at the door") : "on the way"}`
    if (now !== seen.at(-1)) seen.push(now)
  })
  const round = ["luggage at the door", "luggage on the way", "trolley at the lift", "trolley on the way"]
  expect(seen.length).toBeGreaterThan(24)
  for (const [i, each] of seen.entries()) expect(each).toBe(round[i % 4])
  expect(pieces).toEqual({ luggage: new Set([19]), trolley: new Set([16]) })
})

test("in the Hotel, the trolley goes through nobody who is busy, nobody walks through it where it waits, and pets that are petted stay on top of their beds", async () => {
  const { plan } = await loadRoom("hotel")
  const visitors = new Visitors(plan, ROOMS.hotel!)
  const bellhop = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("bellhop"))!
  const [at, other] = [
    { x: 0, y: 0, z: 0 },
    { x: 0, y: 0, z: 0 },
  ]
  const wrong = new Set<string>()
  let petted = 0
  const check = () => {
    visitors.locate(bellhop, at)
    const [sin, cos] = [Math.sin(bellhop.heading), Math.cos(bellhop.heading)]
    for (const walker of visitors.all) {
      const { rest, outing, pet } = walker
      // While it stands there, nobody walks through it either.
      if (walker === bellhop || (!rest && !bellhop.rest) || isAway(walker)) continue
      visitors.locate(walker, other)
      const [x, z] = [other.x - at.x, other.z - at.z]
      const [aside, ahead] = [Math.abs(x * cos - z * sin), x * sin + z * cos]
      if (aside < 0.27 && ahead > 0 && ahead < 0.82) wrong.add(outing!.hangout.key)
      if (rest?.pose === "pet" && pet && ++petted && pet.home!.y - pet.y > 0.05) wrong.add("a pet in the rim")
    }
  }
  check() // the first picture is the only one with less motion
  watch(visitors, 1800, check)
  expect(petted).toBeGreaterThan(1000)
  expect([...wrong]).toEqual([])
})

test("in the Hotel, the front door opens for whoever goes through and the lift for the bellhop, and both shut again", async () => {
  const { plan, pieces } = await loadRoom("hotel")
  const visitors = new Visitors(plan, ROOMS.hotel!)
  /** How wide the way between the two halves of a door is. */
  const gapOf = (left: string, right: string) => {
    const boxes = [left, right].map((name) => new THREE.Box3().setFromObject(pieces[name]!))
    const across = boxes[0]!.getCenter(new THREE.Vector3()).sub(boxes[1]!.getCenter(new THREE.Vector3()))
    const axis = left.startsWith("door") ? "x" : "z"
    return (
      Math.abs(across[axis]) -
      (boxes[0]!.max[axis] - boxes[0]!.min[axis] + boxes[1]!.max[axis] - boxes[1]!.min[axis]) / 2
    )
  }
  const doors = [
    {
      gap: () => gapOf("doorLeft", "doorRight"),
      at: { x: 0, y: 0, z: -2.2 * 1.55 },
      open: [] as number[],
      shut: [] as number[],
    },
    { gap: () => gapOf("liftLeft", "liftRight"), at: plan.lift!, open: [] as number[], shut: [] as number[] },
  ]
  let [inward, leafToWalker] = [0, Infinity]
  const [at, leaf] = [new THREE.Vector3(), new THREE.Line3()]
  watch(visitors, 300, () => {
    movePieces("hotel", pieces, visitors.clock, visitors)
    for (const [name, wide] of [
      ["doorLeft", 0.6],
      ["doorRight", -0.6],
    ] as const) {
      pieces[name]!.updateMatrixWorld()
      leaf.set(pieces[name]!.position, pieces[name]!.localToWorld(new THREE.Vector3(wide, 0, 0)))
      for (const walker of visitors.all.filter(({ rest }) => !rest)) {
        visitors.locate(walker, at)
        leafToWalker = Math.min(leafToWalker, leaf.closestPointToPoint(at, true, new THREE.Vector3()).distanceTo(at))
      }
    }
    for (const [i, door] of doors.entries()) {
      const near = visitors.all
        .filter((walker) => (i === 0 ? !walker.rest : !isAway(walker)))
        .map((walker) => {
          visitors.locate(walker, at)
          return dist(at, door.at)
        })
      if (i === 0) inward = Math.max(inward, new THREE.Box3().setFromObject(pieces["doorLeft"]!).max.z - door.at.z)
      if (Math.min(...near) < 0.25) door.open.push(door.gap())
      else if (Math.min(...near) > 1.5) door.shut.push(door.gap())
    }
  })
  for (const { open, shut } of doors) {
    expect(open.length).toBeGreaterThan(20)
    expect(Math.min(...open)).toBeGreaterThan(0.6) // wider than a penguin with its flippers out
    expect(shut.length).toBeGreaterThan(20)
    expect(Math.max(...shut)).toBeLessThan(0.02)
  }
  expect(inward).toBeLessThan(0.15) // it swings out of the room, away from those inside
  expect(leafToWalker).toBeGreaterThan(0.2) // nobody walks into it, or has it shut on them
})

test("in the Mall, penguins ride up on the left and down on the right, each on a step of its own", async () => {
  const { plan } = await loadRoom("mall")
  const visitors = new Visitors(plan, ROOMS.mall!)
  const deck = Math.max(...plan.aisle.map(({ y }) => y))
  const at = { x: 0, y: 0, z: 0 }
  const rides = { up: 0, down: 0 }
  const wrong = new Set<string>()
  let longestWait = 0
  const waits = new Map<Walker, number>()
  watch(visitors, 900, () => {
    const steps = stepsAt(visitors.clock)
    const taken = new Set<string>()
    for (const walker of visitors.all) {
      const { fromY, toY, progress, rest } = walker
      if (rest || Math.abs(toY - fromY) < 0.5) {
        waits.delete(walker)
        continue
      }
      const way = toY > fromY ? "up" : "down"
      visitors.locate(walker, at)
      if (Math.sign(at.x) !== (way === "up" ? -1 : 1)) wrong.add(`${way} on the wrong side`)
      if (progress === 0) {
        waits.set(walker, (waits.get(walker) ?? 0) + STEP)
        longestWait = Math.max(longestWait, waits.get(walker)!)
        continue
      }
      rides[way]++
      const step = steps.findIndex((share) => Math.abs(share - progress) < 0.001)
      if (step < 0) wrong.add("between two steps")
      for (const near of [step - 2, step - 1, step, step + 1, step + 2])
        if (taken.has(`${way} ${near}`)) wrong.add("two closer than three steps")
      taken.add(`${way} ${step}`)
      const risen = way === "up" ? progress : 1 - progress
      if (Math.abs(at.y - risen * deck) > 0.001) wrong.add("in the air")
    }
  })
  expect(rides.up).toBeGreaterThan(1000)
  expect(rides.down).toBeGreaterThan(1000)
  expect([...wrong]).toEqual([])
  expect(longestWait).toBeLessThan(6)
})

test("in the Mall, whoever bought a balloon or parcels keeps them all the way out of the door", async () => {
  const { plan } = await loadRoom("mall")
  const visitors = new Visitors(plan, ROOMS.mall!)
  const bought = new Map<Walker, string>()
  /** What those have with them who are on their way out, after what they did last. */
  const seen = new Set<string>()
  watch(visitors, 900, () => {
    for (const walker of visitors.all) {
      const { key } = walker.outing!.hangout
      const step = currentStep(walker)
      const [did] = (bought.get(walker) ?? "").split(" ")
      if (key !== AWAY) bought.set(walker, key)
      else if (walker.rest) bought.delete(walker)
      else if (!step?.stay && (did === "balloon" || did === "parcels")) seen.add(`${did}: ${step?.gear}`)
    }
  })
  expect(seen).toEqual(new Set(["balloon: balloon", "parcels: parcels"]))
})

test("in the Mall, whoever has ordered at the counter upstairs never leaves with nothing", async () => {
  const { plan } = await loadRoom("mall")
  const visitors = new Visitors(plan, ROOMS.mall!)
  const last = new Map<Walker, string>()
  const seen = new Set<string>()
  watch(visitors, 900, () => {
    for (const walker of visitors.all) {
      const { key, steps } = walker.outing!.hangout
      if (key === AWAY && last.get(walker)?.startsWith("order")) seen.add(`${steps[0]!.gear}`)
      last.set(walker, key)
    }
  })
  expect(seen).toEqual(new Set(["balloon", "parcels"]))
})

test("in the Mall, the doors are apart for whoever walks through them, and closed when nobody is near on that floor", async () => {
  const { plan } = await loadRoom("mall")
  const visitors = new Visitors(plan, ROOMS.mall!)
  const [, outside, inside] = plan.aisle
  const middle = { x: (outside!.x + inside!.x) / 2, y: 0, z: (outside!.z + inside!.z) / 2 }
  const bits = new Bits(120)
  const at = { x: 0, y: 0, z: 0 }
  const nearest = { through: Infinity, closed: 0 }
  let [passed, alone, moved, last] = [0, 0, 0, NaN]
  watch(visitors, 600, () => {
    bits.clear()
    addRoomParts(bits, "mall", visitors.clock, visitors)
    const pieces = bits.meshes.flatMap(drawn).filter((piece) => dist(piece, middle) < 1.4)
    const apart = Math.min(...pieces.map((piece) => dist(piece, middle)))
    if (last >= 0) moved = Math.max(moved, Math.abs(apart - last))
    last = apart
    let isNear = false
    for (const walker of visitors.all) {
      if (walker.rest) continue
      visitors.locate(walker, at)
      if (at.y > 0.1) continue
      if (dist(at, middle) < 1.5) isNear = true
      const beyond = dist(at, outside!) + dist(at, inside!) - dist(outside!, inside!)
      if (beyond > 0.01) continue
      passed++
      nearest.through = Math.min(nearest.through, ...pieces.map((piece) => dist(piece, at)))
    }
    if (isNear) return
    alone++
    nearest.closed = Math.max(nearest.closed, apart)
  })
  expect(Math.min(passed, alone)).toBeGreaterThan(50)
  expect(nearest.through).toBeGreaterThan(0.45)
  expect(nearest.closed).toBeLessThan(0.3)
  expect(moved / STEP).toBeLessThan(3) // tiles a second: they never jump
})

test("in the Mall, whoever has bought lunch finds a seat to eat it on", async () => {
  const { plan } = await loadRoom("mall")
  const visitors = new Visitors(plan, ROOMS.mall!)
  const last = new Map<Walker, string>()
  const seen = new Set<string>()
  watch(visitors, 3600, () => {
    for (const walker of visitors.all) {
      const { key } = walker.outing!.hangout
      if (last.get(walker)?.startsWith("buyLunch") && key !== last.get(walker)) seen.add(key.split(" ")[0]!)
      last.set(walker, key)
    }
  })
  expect([...seen]).toEqual(["lunch"])
})

test("in the Mall, the closed doors are in their frame, and the steps fill the escalators at any moment", async () => {
  const { plan } = await loadRoom("mall")
  const isInside = solidsOf("rooms/mall")
  const deck = Math.max(...plan.aisle.map(({ y }) => y))
  const ends = plan.aisle.filter((at, i) =>
    [plan.aisle[i - 1], plan.aisle[i + 1]].some((to) => to && Math.abs(to.y - at.y) > 0.5),
  )
  const [back, front] = [Math.min(...ends.map(({ z }) => z)), Math.max(...ends.map(({ z }) => z))]
  const [matrix, size] = [new THREE.Matrix4(), new THREE.Vector3()]
  for (let time = 0; time < ESCALATOR.each; time += 0.02) {
    const bits = new Bits(120)
    addRoomParts(bits, "mall", time, { all: [] } as never)
    const boxes = bits.meshes.find(({ geometry }) => geometry instanceof THREE.BoxGeometry)!
    const pieces = Array.from({ length: boxes.count }, (_, i) => {
      boxes.getMatrixAt(i, matrix)
      size.setFromMatrixScale(matrix)
      return { at: new THREE.Vector3().setFromMatrixPosition(matrix), wide: size.x, high: size.y, deep: size.z }
    })
    const [left, right] = pieces.filter(({ high }) => high > 1) // the leaves
    const middle = left!.at.clone().lerp(right!.at, 0.5)
    const aside = right!.at.clone().sub(left!.at).normalize()
    // The posts of the frame are 0.36 to each side, in the sizes of the script, and it is open between them.
    const isPost = (side: number) =>
      isInside(
        middle
          .clone()
          .addScaledVector(aside, side * 0.369 * 1.7)
          .toArray(),
      )
    expect([-1, 0, 1].map(isPost)).toEqual([true, false, true])
    expect(left!.at.y - left!.high / 2).toBeCloseTo(0)
    for (const side of [-1, 1]) {
      const steps = pieces
        .filter(({ at, wide, high }) => Math.sign(at.x) === side && Math.abs(at.x) < 2 && wide > 0.5 && high > 0.1)
        .toSorted((a, b) => a.at.z - b.at.z)
      let filled = back
      for (const { at, deep } of steps) {
        expect(at.z - deep / 2 - filled).toBeLessThan(0.01)
        filled = Math.max(filled, at.z + deep / 2)
        expect(at.y).toBeLessThan(deck)
        expect(Math.abs(at.x)).toBeCloseTo(Math.abs(ends[0]!.x)) // where they ride
      }
      expect(front - filled).toBeLessThan(0.01)
    }
  }
})

test("in the Mall, whoever rides an escalator stands on a step that is drawn there", async () => {
  const { plan } = await loadRoom("mall")
  const visitors = new Visitors(plan, ROOMS.mall!)
  const bits = new Bits(120)
  const boxes = bits.meshes.find(({ geometry }) => geometry instanceof THREE.BoxGeometry)!
  const [at, matrix, box] = [{ x: 0, y: 0, z: 0 }, new THREE.Matrix4(), new THREE.Box3()]
  let rides = 0
  const off = new Set<string>()
  watch(visitors, 300, () => {
    bits.clear()
    addRoomParts(bits, "mall", visitors.clock, visitors)
    for (const walker of visitors.all) {
      if (walker.progress === 0 || Math.abs(walker.toY - walker.fromY) < 0.5) continue
      visitors.locate(walker, at)
      rides++
      const isOnOne = Array.from({ length: boxes.count }, (_, i) => {
        boxes.getMatrixAt(i, matrix)
        box.setFromCenterAndSize(new THREE.Vector3(), new THREE.Vector3(1, 1, 1)).applyMatrix4(matrix)
        const isUnder = at.x > box.min.x && at.x < box.max.x && at.z > box.min.z - 0.04 && at.z < box.max.z + 0.04
        return isUnder && Math.abs(at.y - box.max.y) < 0.02
      }).some(Boolean)
      if (!isOnOne) off.add(`${walker.progress.toFixed(2)} of the way to ${walker.toY.toFixed(1)}`)
    }
  })
  expect(rides).toBeGreaterThan(500)
  expect([...off]).toEqual([])
})

test("of two who try on hats, one at a time has one on, and the other one likes it or not", () => {
  const answers = new Set<string>()
  const wrong = new Set<number>()
  for (let time = 0; time < 6 * TURNS.fit; time += 0.1) {
    const [one, other] = [fitting(time + TURNS.fit), fitting(time)]
    const answer = one.nod > 0.1 ? "nods" : Math.abs(one.shake) > 0.1 ? "shakes its head" : "waits"
    answers.add(answer)
    if (one.isOn && other.isOn) wrong.add(time)
    if (answer !== "waits" && !other.isOn) wrong.add(time)
  }
  expect([...wrong]).toEqual([])
  expect(answers).toEqual(new Set(["waits", "nods", "shakes its head"]))
})

/** How somebody holds itself who does something in time with others. */
function stanceIn(visitors: Visitors, walker: Walker) {
  const stance = { ...STANDING }
  POSES[walker.rest!.pose](visitors.clock - currentStep(walker)!.stay!.offset!, stance)
  return stance
}

/** The Sport Shop with those in it, and what moves in it at some moment: its balls, and points on each of its curtains, at the height
 * of who goes through. */
async function sportShop() {
  const { plan, pieces } = await loadRoom("sportShop")
  const visitors = new Visitors(plan, ROOMS.sportShop!)
  const balls = () => {
    const bits = new Bits(40)
    addRoomParts(bits, "sportShop", visitors.clock, visitors)
    return drawn(bits.meshes.find(({ geometry }) => geometry.type === "SphereGeometry")!)
  }
  const curtains = [0, 1, 2].map((k) => pieces[`curtain${k}`]!)
  const cloth = curtains.map(({ geometry }) => {
    const points = geometry.getAttribute("position")
    const all = Array.from({ length: points.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(points, i))
    return all.filter(({ y }) => y > 0.2 && y < 0.4)
  })
  const folds = () => {
    movePieces("sportShop", pieces, visitors.clock, visitors)
    return curtains.map((curtain, k) => {
      curtain.updateMatrixWorld()
      return cloth[k]!.map((point) => point.clone().applyMatrix4(curtain.matrixWorld))
    })
  }
  const at = (activity: string) =>
    visitors.all.filter(({ rest, outing }) => rest && outing!.hangout.key.startsWith(`${activity} `))
  return { plan, visitors, balls, folds, pieces, at }
}

/** How far somebody has turned away from a place, in radians. */
const lookingPast = ({ toX, toZ, heading }: Walker, x: number, z: number) =>
  Math.acos(Math.min(1, Math.cos(heading - Math.atan2(x - toX, z - toZ))))

test("in the Sport Shop, two take turns with a ball that never vanishes or jumps, and two throws in three go in", async () => {
  const { visitors, balls: ballsNow, at } = await sportShop()
  const ring = edgePointsOf("rooms/sportShop", 0.05).filter(
    ([x, up, z]) => Math.abs(up - HOOP.y) < 0.04 && Math.hypot(x - HOOP.x, z - HOOP.z) < 0.26,
  )
  for (const [i, middle] of [HOOP.x, HOOP.z].entries()) {
    const sides = ring.map((point) => point[i * 2]! - middle)
    expect(Math.min(...sides)).toBeCloseTo(-Math.max(...sides), 1)
  }
  const isInside = solidsOf("rooms/sportShop")
  const throws: { time: number; by: Walker; far: number; isIn: boolean }[] = []
  const past: number[] = []
  let before = ballsNow()[0]!
  let fastest = 0
  watch(visitors, 1200, () => {
    const balls = ballsNow()
    expect(balls).toHaveLength(1)
    const [ball] = balls as [THREE.Vector3]
    fastest = Math.max(fastest, ball.distanceTo(before) / STEP)
    expect(isInside([ball.x, ball.y, ball.z])).toBe(false)
    const isAtHoop = Math.hypot(ball.x - HOOP.x, ball.z - HOOP.z) < 0.05
    if (before.y < 1 && ball.y >= 1) {
      const by = at("hoops").find((player) => stanceIn(visitors, player).leftForward > 1.5)!
      throws.push({ time: visitors.clock, by, far: Math.hypot(by.toX - ball.x, by.toZ - ball.z), isIn: false })
      past.push(lookingPast(by, HOOP.x, HOOP.z))
    } else if (isAtHoop && ball.y < HOOP.y - 0.2 && throws.length > 0) throws.at(-1)!.isIn = true
    const [one, other] = at("hoops").filter(({ rest }) => rest!.pose === "hoops")
    if (one && other) {
      const time = (visitors.clock - currentStep(one)!.stay!.offset!) % TURNS.hoops
      const isBeginning = time > STEP / 2 && time < HOOPS.picks // when they look at each other
      if (isBeginning) past.push(lookingPast(one, other.toX, other.toZ), lookingPast(other, one.toX, one.toZ))
    }
    before = ball
  })
  expect(fastest).toBeLessThan(6.5) // as fast as it lands after a throw
  expect(throws.length).toBeGreaterThan(60)
  expect(Math.max(...throws.map(({ far }) => far))).toBeLessThan(0.6)
  expect(Math.max(...past)).toBeLessThan(0.1)
  expect(throws.filter(({ isIn }) => isIn).length / throws.length).toBeCloseTo(2 / 3, 1)
  const again = throws.slice(1).filter(({ time, by }, i) => time - throws[i]!.time < 8 && by === throws[i]!.by)
  expect(again).toEqual([])
})

/** How wide a curtain is just now. */
const wideOf = (fold: THREE.Vector3[]) => new THREE.Box3().setFromPoints(fold).getSize(new THREE.Vector3()).length()

test("in the Sport Shop, two change behind curtains that open for them, and keep on what they liked until they have left", async () => {
  const wrong = new Set<string>()
  let [changes, sales] = [0, 0]
  /** How far a closed curtain moves in a step, while somebody changes behind it. */
  const swings: number[] = []
  // Many short visits too, as those who are at it when the room opens have on what they came out in.
  for (const seconds of [1200, ...Array.from({ length: 20 }, () => 9)]) {
    const { visitors, folds: foldsNow, at } = await sportShop()
    const worn = new Map<Walker, string | undefined>()
    const back = new Set<Walker>()
    let before = foldsNow()
    watch(visitors, seconds, () => {
      const folds = foldsNow()
      for (const walker of visitors.all) {
        if (isAway(walker)) back.add(walker)
        else if (walker.rest && back.delete(walker) && walker.outing!.hangout.wears) wrong.add("comes back in it")
      }
      // Two rooms have somebody before them. The third is never used, and its curtain is always a little open.
      const shut = folds.slice(0, 2).filter((fold) => wideOf(fold) > 0.84).length + Number(wideOf(folds[2]!) > 0.6)
      const isPassing = at("change").some((each) => each.rest!.pose === "walk" && !currentStep(each)!.stay!.hidden)
      if (shut < (isPassing ? 2 : 3)) wrong.add("a curtain is open for nobody")
      const swing = Math.max(...folds.map(([point], k) => point!.distanceTo(before[k]![0]!)))
      if (at("change").some((each) => currentStep(each)!.stay!.hidden) && shut === 3) swings.push(swing)
      before = folds
      const [one, other] = at("change").map(({ outing }) => outing!.hangout.wears)
      if (one && one === other) wrong.add("both wear the same")
      for (const walker of at("change")) {
        const { hidden, offset } = currentStep(walker)!.stay!
        const isHidden = hidden === true
        const { wears } = walker.outing!.hangout
        const { x, z } = currentStep(walker)!
        if (isHidden && Math.hypot(walker.toX - x, walker.toZ - z) < 1) wrong.add("is hidden before the curtain")
        if (worn.has(walker) && worn.get(walker) !== wears) {
          changes++
          if (!isHidden) wrong.add(`puts on ${wears} before everybody`)
        }
        worn.set(walker, wears)
        // By then each has changed once.
        const time = (visitors.clock - offset!) % TURNS.dress
        if (time > 2 * DRESSING.lasts && !wears) wrong.add("has nothing on")
        const isGoing = time % DRESSING.lasts < DRESSING.gone
        if (walker.rest!.pose === "walk" && !isHidden && lookingPast(walker, x, z) > 1 !== isGoing)
          wrong.add("walks backward")
        const isNear = (fold: THREE.Vector3) => Math.hypot(fold.x - walker.toX, fold.z - walker.toZ) < 0.15
        if (!isHidden && folds.flat().some(isNear)) wrong.add("walks through the curtain")
      }
      for (const [walker, wears] of worn) {
        if (walker.outing!.hangout.key.startsWith("change")) continue
        if (walker.outing!.hangout.wears !== wears) wrong.add(`has lost its ${wears}`)
        if (isAway(walker) && worn.delete(walker) && wears) sales++
      }
    })
  }
  expect([...wrong]).toEqual([])
  expect(Math.max(...swings)).toBeGreaterThan(0.02)
  expect(Math.max(...swings)).toBeLessThan(0.06)
  expect(changes).toBeGreaterThan(20)
  expect(sales).toBeGreaterThan(5)
})

test("in the Sport Shop, one of two on the bikes wins each race", async () => {
  const { visitors, at } = await sportShop()
  const cheering = new Set<number>()
  let races = 0
  watch(visitors, 1200, () => {
    const riders = at("ride").filter(({ rest }) => rest!.pose === "race")
    if (riders.length < 2) return
    const times = riders.map((rider) => visitors.clock - currentStep(rider)!.stay!.offset!)
    if (times.some((time) => time % RACE.ahead < RACE.ends + 0.5 || time % RACE.ahead > RACE.lasts)) return
    races += STEP
    cheering.add(riders.filter((rider) => stanceIn(visitors, rider).leftOut > 1.5).length)
  })
  expect(races).toBeGreaterThan(20)
  expect(cheering).toEqual(new Set([1]))
})

/** Where the basketball is, some seconds into a game of one. */
const ballOfOne = (time: number) => new THREE.Vector3().copy(basketballAt(time, 1))

test("the ball of the Sport Shop never jumps, and is only bounced by whoever has it in its flippers", () => {
  const over = HOOPS.turns * HOOPS.lasts
  for (let time = 0; time < over; time += 0.001)
    expect(ballOfOne(time).distanceTo(ballOfOne(time + 0.001))).toBeLessThan(0.012)
  for (let k = 1; k < HOOPS.turns; k++)
    expect(ballOfOne(k * HOOPS.lasts + 0.3).y).toBeCloseTo(ballOfOne(k * HOOPS.lasts + HOOPS.dribbles).y)
})

test.each(["sled", "swimRing"] as const)(
  "in the Sport Shop, whoever tries the %s hops in and out over its side",
  async (what) => {
    const { plan, visitors } = await sportShop()
    const { x, z } = plan.spots.find(({ activity }) => activity === what)!
    const ways = new Set<string>()
    watch(visitors, 600, () => {
      for (const walker of visitors.all) {
        const isIn = Math.hypot(walker.fromX - x, walker.fromZ - z) < 0.1
        const isGoingIn = Math.hypot(walker.toX - x, walker.toZ - z) < 0.1
        if (!walker.rest && isIn !== isGoingIn) ways.add(`${isIn ? "out" : "in"} ${currentStep(walker)!.gait}`)
      }
    })
    expect([...ways].toSorted()).toEqual(["in hop", "out hop"])
  },
)

test("the door of the Sport Shop is open for whoever goes through it, and else closed", async () => {
  const { plan, visitors, pieces } = await sportShop()
  const { x, z } = plan.aisle[1]!
  const seen = new Set<string>()
  watch(visitors, 600, () => {
    movePieces("sportShop", pieces, visitors.clock, visitors)
    const far = visitors.all.map(({ rest, fromX, fromZ, toX, toZ, progress: t }) =>
      rest ? Infinity : Math.hypot(fromX + (toX - fromX) * t - x, fromZ + (toZ - fromZ) * t - (z + 0.4 * 1.55)),
    )
    const turned = pieces["door"]!.rotation.y
    if (Math.min(...far) < 0.4) seen.add(`somebody ${turned > 1.4}`)
    if (Math.min(...far) > 1.3) seen.add(`nobody ${turned > 0}`)
  })
  expect(seen).toEqual(new Set(["somebody true", "nobody false"]))
})

/** The Dance Lounge, with those there who are busy with something, and what is drawn of its own parts in one form. */
async function lounge() {
  const { plan, games } = await loadRoom("danceLounge")
  const visitors = new Visitors(plan, ROOMS.danceLounge)
  const busy = (what: string) =>
    visitors.all.filter(({ rest, outing }) => rest && outing!.hangout.key.startsWith(`${what} `))
  const { crowd } = layer()
  const parts = (form: number) => {
    crowd.clear()
    addRoomParts(crowd.bits, "danceLounge", visitors.clock, visitors)
    return crowd.bits.meshes[form]!
  }
  return { plan, games, visitors, busy, crowd, parts }
}

const onBothSides = (...each: string[]) => new Set([0, 1].flatMap((side) => each.map((what) => `${side} ${what}`)))

/** How many bars are lit for each digit. */
const BARS = [6, 2, 5, 5, 4, 5, 6, 3, 7, 6]

test("in the Dance Lounge, red and blue throw in turns, a target tips when it is hit, the score counts that, and the winner celebrates", async () => {
  const { visitors, busy, crowd, parts } = await lounge()
  const targets = TARGETS.map(({ x, up, z }) => new THREE.Vector3(x, up, z).multiplyScalar(1.55))
  /** At which places something was hit. */
  const places = new Set<number>()
  /** What was seen for each throw, at each end, and of the score. */
  const [landed, tipped, ends] = [new Set<string>(), new Set<string>(), new Set<string>()]
  const wrong = new Set<number>()
  let mostInTheAir = 0
  watch(visitors, 900, () => {
    const { match } = visitors.lounge!
    const players = busy("throw").filter((walker) => currentStep(walker)!.stay!.offset !== undefined)
    if (!match || players.length < 2) return
    const { clock } = visitors
    const [red, blue] = [scoreOf(match, 0, clock), scoreOf(match, 1, clock)]
    let inTheAir = 0
    for (const walker of players) {
      const side = Number(walker.toX > 0)
      const { pose } = walker.rest!
      const [own, other] = side ? [blue, red] : [red, blue]
      if (pose === "rejoice" || pose === "stoop") ends.add(`${side} ${pose} ${own.points > other.points}`)
      if (pose !== "throw") continue
      const since = (clock - match.first[side]!) % THROW.every
      const place = aimOf(side, Math.floor((clock - match.first[side]!) / THROW.every))
      const says = own.ago !== undefined && own.ago < 1 ? "hits" : "misses"
      if (since > 1.05 && since < THROW.lands) inTheAir++
      if (since > THROW.lands && since < THROW.lands + 0.15) {
        crowd.clear()
        crowd.draw(visitors, STEP)
        const far = Math.min(...drawn(crowd.bits.meshes[0]!).map((ball) => ball.distanceTo(targets[place]!)))
        if (says === "hits") places.add(place)
        landed.add(`${side} ${says} ${far < 0.1 ? "in the middle" : far > 0.35 && far < 0.9 ? "beside" : far}`)
      } else if (since > 2 && since < 2.3) {
        const { x, y } = targets[place]!
        const rings = drawn(parts(9)).filter((at) => Math.hypot(at.x - x, at.y - y) < 0.05)
        // Its rings lie over each other then, and otherwise one before the other.
        const [low, high] = [Math.min(...rings.map((at) => at.y)), Math.max(...rings.map((at) => at.y))]
        tipped.add(`${side} ${says} ${rings.length === 5 ? (high - low > 0.02 ? "lies" : "stands") : "is gone"}`)
      }
    }
    mostInTheAir = Math.max(mostInTheAir, inTheAir)
    if (timeLeft(match, clock) < 0 && red.points === blue.points) ends.add("a draw")
    const numbers = drawn(parts(4))
    const lit = numbers.filter(({ y }) => y < 1)
    const left = Math.max(0, Math.ceil(timeLeft(match, clock)))
    // Two digits for no minutes, two dots, and two digits for the seconds.
    const bars = 2 * BARS[0]! + 2 + BARS[Math.floor(left / 10)]! + BARS[left % 10]!
    if (numbers.length - lit.length !== bars) wrong.add(clock)
    for (const [side, { points }] of [red, blue].entries())
      if (lit.filter(({ x }) => x > 0 === (side === 1)).length !== BARS[0]! + BARS[points]!) wrong.add(clock)
  })
  expect(landed).toEqual(onBothSides("hits in the middle", "misses beside"))
  expect(tipped).toEqual(onBothSides("hits lies", "misses stands"))
  expect(ends).toEqual(onBothSides("rejoice true", "stoop false"))
  expect(mostInTheAir).toBe(1)
  expect(places.size).toBe(TARGETS.length)
  expect([...wrong]).toEqual([])
})

test("in the Dance Lounge, two at the targets are in the middle of a match in the first picture", async () => {
  const { plan } = await loadRoom("danceLounge")
  const pairs = Array.from({ length: 30 }, () => new Visitors(plan, ROOMS.danceLounge)).flatMap((visitors) => {
    const players = visitors.all.filter(({ rest, outing }) => rest && outing!.hangout.key.startsWith("throw "))
    return players.length === 2 ? [{ match: visitors.lounge!.match, players }] : []
  })
  expect(pairs.length).toBeGreaterThan(5)
  for (const { match, players } of pairs) {
    expect(match).toBeDefined()
    for (const { rest } of players) expect(rest!.distance).toBeGreaterThan(2)
  }
})

test("in the Dance Lounge, a snowball that misses flies clear of the target, and one that hits lands on it", async () => {
  const { visitors, busy } = await lounge()
  const seen = new Set<string>()
  watch(visitors, 300, () => {
    for (const { rest, toX, toZ, heading } of busy("throw")) {
      const { match } = visitors.lounge!
      const side = Number(toX > 0)
      const throws = match ? (visitors.clock - match.first[side]!) / THROW.every : 0
      if (rest!.pose !== "throw" || throws < 0 || throws % 1 > 0.5) continue // then it turns to its next target
      const { x, up, z } = TARGETS[aimOf(side, Math.floor(throws))]!
      const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
      let least = Infinity
      for (let time = 1.06; time < THROW.lands; time += 0.002) {
        const ball = snowballAt(time, rest!.distance, rest!.hitUp, rest!.lob)!
        expect(ball.up).toBeLessThan(1.33 * 1.55) // under the top of the frame
        const [right, ahead] = [
          toX + sin * ball.ahead + cos * ball.side! - x * 1.55,
          toZ + cos * ball.ahead - sin * ball.side! - z * 1.55,
        ]
        least = Math.min(least, Math.hypot(right, ahead, ball.up - up * 1.55))
      }
      seen.add(
        `${side} ${least < 0.05 ? "hits" : least > 0.17 * 1.55 + 0.05 ? "clear" : `grazes at ${least.toFixed(2)}`}`,
      )
    }
  })
  expect(seen).toEqual(onBothSides("hits", "clear"))
})

test("in the Dance Lounge, a friend cheers beside whoever plays at a machine, and one sees who has won in the end", async () => {
  const { plan, games, visitors, busy } = await lounge()
  expect(plan.spots.filter(({ activity }) => activity === "arcade").length).toBeLessThan(games.length) // one is free to play
  /** What a player and its friend do together, during a game and at the end. */
  const [during, ends] = [new Set<string>(), new Set<string>()]
  let [cheered, alone] = [0, 0]
  watch(visitors, 1200, () => {
    for (const player of busy("arcade")) {
      const friend = busy("cheerOn").find(({ toX, toZ }) => Math.hypot(toX - player.toX, toZ - player.toZ) < 1)
      if (friend) cheered++
      else alone++
      const left = Math.min(...[player, friend].map((each) => (each ? each.rest!.seconds - each.rest!.time : Infinity)))
      const poses = `${player.rest!.pose} ${friend?.rest!.pose ?? "alone"}`
      if (left > 3) during.add(poses)
      else if (left < 2.5) ends.add(poses)
    }
  })
  expect(cheered).toBeGreaterThan(alone)
  expect(during).toEqual(new Set(["play talk", "play rejoice", "play alone"]))
  expect(ends).toEqual(new Set(["rejoice rejoice", "stoop talk", "rejoice alone", "stoop alone"]))
})

test("in the Dance Lounge, those who look down through the window in the floor wave now and then", async () => {
  const { visitors, busy } = await lounge()
  const seen = new Set<string>()
  watch(visitors, 60, () => {
    for (const { rest, toX, toZ, heading } of busy("lookDown")) {
      seen.add(rest!.pose)
      expect(Math.cos(heading - Math.atan2(-toX, 0.95 * 1.55 - toZ))).toBeCloseTo(1)
    }
  })
  expect(seen).toEqual(new Set(["stoop", "wave"]))
})

test("in the Dance Lounge, targets rise and sink without a jump, and each stands in its color until the snowball is there", async () => {
  const { visitors, busy, parts } = await lounge()
  const wrong = new Set<string>()
  let before: number[] | undefined
  let flights = 0
  const color = new THREE.Color()
  for (let time = 0; time < 300; time += 1 / 30) {
    visitors.advance(1 / 30)
    const [discs, { match }] = [parts(9), visitors.lounge!]
    const at = drawn(discs)
    const rings = TARGETS.map(({ x }) => at.flatMap((ring, i) => (Math.abs(ring.x - x * 1.55) < 0.01 ? [i] : [])))
    const heights = rings.map(([ring], i) => (ring === undefined ? TARGETS[i]!.up - 0.52 : at[ring]!.y / 1.55))
    if (before && heights.some((height, i) => Math.abs(height - before![i]!) > 0.12)) wrong.add("one jumps")
    before = heights
    for (const { rest, toX } of match ? busy("throw") : []) {
      const side = Number(toX > 0)
      const throws = (visitors.clock - match!.first[side]!) / THROW.every
      const since = (throws % 1) * THROW.every
      if (rest!.pose !== "throw" || throws < 0 || since < 1.06 || since > THROW.lands) continue
      flights++
      const place = aimOf(side, Math.floor(throws))
      const ring = rings[place]![1]
      if (ring === undefined || heights[place]! < TARGETS[place]!.up - 0.01) wrong.add("one isn't up")
      else if (Math.abs(at[ring]!.y - TARGETS[place]!.up * 1.55) > 0.001) wrong.add("one tips too early")
      else {
        discs.getColorAt(ring, color)
        if (color.b > color.r !== Boolean(side)) wrong.add("one has the other color")
      }
    }
  }
  expect([...wrong]).toEqual([])
  expect(flights).toBeGreaterThan(200)
})

test("in the Dance Lounge, nobody walks over the window in the floor, or through the end of the railing at the stairs", async () => {
  const { visitors } = await lounge()
  const at = { x: 0, y: 0, z: 0 }
  const railing = edgePointsOf("rooms/danceLounge", 0.1).filter(
    ([x, y, z]) => Math.abs(x / 1.55 - 2.655) < 0.06 && y > 0.4 && y < 0.6 && z / 1.55 < 0.5,
  )
  let [nearest, toRailing] = [Infinity, Infinity]
  watch(visitors, 900, () => {
    for (const walker of visitors.all) {
      visitors.locate(walker, at)
      if (at.y > -0.1) for (const [x, , z] of railing) toRailing = Math.min(toRailing, Math.hypot(at.x - x, at.z - z))
      nearest = Math.min(nearest, Math.hypot(at.x / 1.55 / 0.875, (at.z / 1.55 - 0.95) / 0.835))
    }
  })
  expect(nearest).toBeGreaterThan(1)
  expect(toRailing).toBeGreaterThan(0.13)
})

test("in the Dance Lounge, the neon glows even after the lamp of the Beacon was off", async () => {
  const { visitors } = await lounge()
  const room = await loadRoom("danceLounge")
  setLamp(0)
  movePieces("danceLounge", room.pieces, 0, visitors)
  const glow = (room.model.materials as THREE.MeshBasicMaterial[]).filter(
    ({ blending }) => blending === THREE.AdditiveBlending,
  )
  expect(glow.map(({ color }) => color.getHex())).toEqual([0xffffff])
})

test("in the Dance Lounge, a can drops in the machine after a push, is drunk up, and flies into the bin without a jump", async () => {
  const { visitors, busy, crowd } = await lounge()
  while (!busy("can").some(({ rest }) => rest!.time < 0.1)) visitors.advance(1 / 60)
  const stance = { ...STANDING }
  POSES.getCan(CAN.pushes[0]! + 0.45, stance)
  expect(Math.min(stance.leftForward, stance.rightForward)).toBeGreaterThan(1) // both flippers at the machine
  const [guest] = busy("can")
  const place = { x: guest!.toX, y: 0, z: guest!.toZ, heading: guest!.heading }
  const way: THREE.Vector3[] = []
  for (let time = 0; time < guest!.rest!.seconds; time += 1 / 60) {
    crowd.clear()
    addHeld(crowd.bits, "getCan", time, place)
    const [can] = drawn(crowd.bits.meshes[1]!)
    if (can) way.push(can)
  }
  expect(way[0]!.x).toBeLessThan(-2.58 * 1.55) // in the machine
  const landed = way[Math.round((CAN.taken - CAN.drops) * 60) - 6]!
  expect(landed.y - 0.1225 / 2).toBeGreaterThan(0.1 * 1.55 - 0.005) // on the floor of its tray, not in it
  expect(Math.max(...way.slice(1).map((at, i) => at.distanceTo(way[i]!)))).toBeLessThan(0.07)
  expect(way.at(-1)!.distanceTo(new THREE.Vector3(-3.045, 0.15, 0.25).multiplyScalar(1.55))).toBeLessThan(0.12)
})

test.each(Object.keys(ROOMS) as RoomName[])("in the %s, nobody stands or sits inside something", async (room) => {
  const { plan } = await loadRoom(room)
  const isInside = solidsOf(`rooms/${room}`)
  const body = [0.12, 0.22, 0.32].flatMap((up) =>
    [
      [0, 0],
      [0.09, 0],
      [-0.09, 0],
      [0, 0.09],
      [0, -0.09],
    ].map(([x, z]) => ({ x: x!, up, z: z! })),
  )
  const wrong = plan.spots
    .filter(({ activity }) => activity !== "swim") // in the water
    .filter((spot) => body.some(({ x, up, z }) => isInside([spot.x + x, spot.y + up, spot.z + z])))
  expect(wrong.map(({ activity, x, z }) => `${activity} at ${x.toFixed(2)}, ${z.toFixed(2)}`)).toEqual([])
})

/** How far to the side of its way a penguin may walk. */
const ASIDE = 0.13
/** Where nothing solid may be: at a penguin's feet, its middle and its head. */
const [FEET, UP] = [0.15, [0.3, 0.36, 0.42]]
/** The last bit of the way up onto something, such as a seat, where the feet go into it. */
const ONTO = 0.75

test.each(Object.keys(ROOMS) as RoomName[])(
  "in the %s, nobody walks through anything solid, from whichever place to whichever other",
  async (room) => {
    const { plan } = await loadRoom(room)
    const isInside = solidsOf(`rooms/${room}`)
    const isSolidOn = ([a, b]: [Point3, Point3]) => {
      const length = dist(a, b)
      const up = Math.abs(a.y - b.y) > 0.01 ? plan.spots.find((spot) => spot === a || spot === b) : undefined
      const parts = Math.ceil(length / 0.1)
      return Array.from({ length: parts + 1 }, (_, i) => i / parts).some((share) =>
        [0, ASIDE / length].some((right) => {
          const at = {
            x: a.x + (b.x - a.x) * share - (b.z - a.z) * right,
            y: a.y + (b.y - a.y) * share,
            z: a.z + (b.z - a.z) * share + (b.x - a.x) * right,
          }
          const heights = up && dist(at, up) < ONTO ? UP : [FEET, ...UP]
          return at.y >= 0 && heights.some((height) => isInside([at.x, at.y + height, at.z])) // below 0 is in the water
        }),
      )
    }
    // The first stretch of the aisle is out of sight: behind the door, or on the stairs below the floor.
    const [away, door] = plan.aisle
    const seen = stretchesIn(plan).filter((ends) => !(ends.includes(away!) && ends.includes(door!)))
    expect(seen.filter(isSolidOn).map(named)).toEqual([])
  },
)

test.each([
  ["nightClub", 0.09],
  ["attic", 0.12], // on a steep stair
] as const)("in the %s, everybody's feet are on the floor and the steps, not in or over them", async (room, most) => {
  const { plan } = await loadRoom(room)
  const surface = surfaceOf(trianglesOf(`rooms/${room}`))
  const isSeat = (place: Point3) => plan.spots.some((spot) => spot === place && spot.y > 0.2)
  const off = stretchesIn(plan)
    .filter((ends) => !ends.some(isSeat) && !ends.includes(plan.aisle[0]!)) // which is behind the door
    .flatMap(([a, b]) =>
      Array.from({ length: 21 }, (_, i) => {
        const [x, y, z] = (["x", "y", "z"] as const).map((axis) => a[axis] + ((b[axis] - a[axis]) * i) / 20)
        return Math.abs(y! - surface([x!, y!, z!], 0.15))
      }),
    )
  expect(Math.max(...off)).toBeLessThan(most)
})

test("in the Night Club, nobody walks along inside somebody else who goes the same way", async () => {
  const { plan } = await loadRoom("nightClub")
  const visitors = new Visitors(plan, ROOMS.nightClub!)
  const [at, other] = [
    { x: 0, y: 0, z: 0 },
    { x: 0, y: 0, z: 0 },
  ]
  /** For how long each two have been in one place. */
  const together = new Map<string, number>()
  let longest = 0
  watch(visitors, 1800, () => {
    for (const [i, one] of visitors.all.entries())
      for (const [k, two] of visitors.all.slice(0, i).entries()) {
        visitors.locate(one, at)
        visitors.locate(two, other)
        const isOne = !one.rest && !two.rest && dist(at, other) < 0.25 && Math.cos(one.heading - two.heading) > 0.5
        const time = isOne ? (together.get(`${i} ${k}`) ?? 0) + STEP : 0
        together.set(`${i} ${k}`, time)
        longest = Math.max(longest, time)
      }
  })
  expect(longest).toBeLessThan(1)
})

/** Whether there are four in a row among some discs, in whichever direction. */
function hasFour(discs: readonly { column: number; up: number }[]) {
  const has = (column: number, up: number) => discs.some((disc) => disc.column === column && disc.up === up)
  const ways = [
    [1, 0],
    [0, 1],
    [1, 1],
    [1, -1],
  ] as const
  return discs.some(({ column, up }) =>
    ways.some(([x, y]) => [0, 1, 2, 3].every((k) => has(column + k * x, up + k * y))),
  )
}

test("of two at a board of four in a row, whoever began has four in a row in the end, and nobody before that", () => {
  for (const columns of GAMES_PLAYED) {
    for (let since = 0; since < WON - 0.2; since += 0.5) {
      const all = [true, false].map((isFirst) => discsAt(columns, since, isFirst))
      expect(all.some(hasFour)).toBe(false)
      for (const { column, up } of all.flat()) {
        expect(column).toBeLessThan(BOARD.columns)
        expect(up).toBeLessThanOrEqual(BOARD.rows)
      }
    }
    expect(hasFour(discsAt(columns, WON, true))).toBe(true)
    // Each disc goes to the board while its flipper reaches out.
    const reaching = [true, false].flatMap((isFirst) =>
      Array.from({ length: Math.floor(WON / 0.05) }, (_, i) => i * 0.05).flatMap((since) => {
        if (!discsAt(columns, since, isFirst).some(({ reached }) => reached > 0.4 && reached < 1)) return []
        const stance = { ...STANDING }
        POSES.ponder(since + (isFirst ? 0 : TURNS.ponder), stance)
        return [stance.leftForward]
      }),
    )
    expect(Math.min(...reaching)).toBeGreaterThan(0.9)
    expect(hasFour(discsAt(columns, WON, false))).toBe(false)
  }
})

test.each(["skiLodge", "attic"] as const)(
  "in the %s, a disc after the other lands in the board between two who play, and only one of them celebrates",
  async (room) => {
    const { plan } = await loadRoom(room)
    const visitors = new Visitors(plan, ROOMS[room]!)
    const { crowd, draw } = layer()
    /** The most discs drawn between two, and whether one celebrated while the other clapped, for each game. */
    const games = new Map<object, { most: number; ends: Set<string> }>()
    let off = 0
    watch(visitors, 600, () => {
      draw(visitors)
      const pieces = crowd.bits.meshes.flatMap(drawn)
      for (const one of visitors.all) {
        const stay = one.rest && currentStep(one)!.stay!
        const other = visitors.all.find(({ outing }) => outing!.hangout.key === stay?.company?.[0])
        const theirs = other?.rest && currentStep(other)!.stay!
        if (!stay?.discs || !theirs?.discs || Math.sin(stay.heading) < 0) continue
        if (stay.color === theirs.color) off++
        if (!games.has(stay)) games.set(stay, { most: 0, ends: new Set() })
        const game = games.get(stay)!
        const landed = [...stay.discs, ...theirs.discs].filter(({ up, reached }) => reached === 1 && up < BOARD.rows)
        game.most = Math.max(game.most, landed.length)
        const poses = [one.rest!.pose, other!.rest!.pose].toSorted().join()
        if (/clap|rejoice/.test(poses)) game.ends.add(poses)
        const winner = [one, other!].find(({ rest }) => rest!.pose === "rejoice")
        if (winner && !hasFour(currentStep(winner)!.stay!.discs!)) off++
        // They are drawn halfway between the two, over the table.
        const [x, z] = [(one.toX + other!.toX) / 2, (one.toZ + other!.toZ) / 2]
        const near = pieces.filter((piece) => Math.hypot(piece.x - x, piece.z - z) < 0.25 && piece.y > one.toY + 0.25)
        if (new Set(near.map((piece) => `${piece.x.toFixed(2)} ${piece.y.toFixed(2)}`)).size < landed.length) off++
      }
    })
    const played = [...games.values()].filter(({ ends }) => ends.size > 0)
    expect(played.length).toBeGreaterThan(5)
    for (const { most, ends } of played) {
      expect(most).toBe(9)
      expect(ends).toEqual(new Set(["clap,rejoice"]))
    }
    expect(off).toBe(0)
  },
)

/** The two sides of the door that is drawn in a room, seen from above. It is the widest box there. */
function doorOf(room: RoomName, visitors: Visitors) {
  const bits = new Bits(100)
  addRoomParts(bits, room, visitors.clock, visitors)
  const boxes = bits.meshes.find(({ geometry }) => geometry instanceof THREE.BoxGeometry)!
  const all = Array.from({ length: boxes.count }, (_, i) =>
    [-0.5, 0.5].map((side) =>
      new THREE.Vector3(side, 0, 0)
        .applyMatrix4(new THREE.Matrix4().fromArray(boxes.instanceMatrix.array, i * 16))
        .setY(0),
    ),
  ).map(([one, other]) => new THREE.Line3(one, other))
  return all.reduce((widest, box) => (box.distance() > widest.distance() + 0.01 ? box : widest))
}

/** How far somebody is from a door, seen from above. */
const fromDoor = ({ x, z }: { x: number; z: number }, door: THREE.Line3) =>
  door.closestPointToPoint(new THREE.Vector3(x, 0, z), true, new THREE.Vector3()).distanceTo(new THREE.Vector3(x, 0, z))

test("in the Ski Lodge, somebody comes in by the open fishing door, holds up a fish, and those on the bench clap", async () => {
  const { plan } = await loadRoom("skiLodge")
  const visitors = new Visitors(plan, ROOMS.skiLodge!)
  const fisher = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("fisher"))!
  const post = plan.spots.find(({ activity }) => activity === "fisher")!
  /** The room's side of the wall that the door is in. */
  const wall = -2.2 * post.scale
  const [seen, wrong] = [new Set<string>(), new Set<string>()]
  const colors = new Set<number | undefined>()
  const { crowd, draw } = layer()
  /** How many pieces of the fish and its line are drawn beside it, in each picture in which it holds that up. */
  const pieces: number[] = []
  let last = fisher.toZ
  watch(visitors, 400, () => {
    const { hidden, color } = currentStep(fisher)!.stay!
    if (Math.abs(fisher.toZ - last) / STEP > 1.5) wrong.add("it jumps")
    const door = doorOf("skiLodge", visitors)
    if (!hidden && fromDoor({ x: fisher.toX, z: fisher.toZ }, door) < 0.17) wrong.add("through the door")
    if (doorAt(visitors.clock) === 0 && dist(door.getCenter(new THREE.Vector3()), { ...post, z: wall }) > 0.12)
      wrong.add("the door isn't shut")
    if (hidden && fisher.toZ > wall) wrong.add("gone while in the room")
    if (fisher.toZ < last && Math.cos(fisher.heading) > -0.9) wrong.add("goes out backwards")
    draw(visitors)
    const outside = crowd.bits.meshes.flatMap(drawn).filter(({ x, z }) => Math.abs(x - post.x) < 0.5 && z < wall)
    if (hidden && outside.length > 0) wrong.add("the fish is outside alone")
    last = fisher.toZ
    const isShowing = fisher.rest!.pose === "show"
    for (const { rest, outing } of visitors.all)
      if (rest && rest.pose !== "shiver" && outing!.hangout.key.startsWith("sit")) seen.add(`${rest.pose} ${isShowing}`)
    if (!isShowing) return
    colors.add(color)
    const near = crowd.bits.meshes.flatMap(drawn).filter(({ x, z }) => Math.hypot(x - post.x, z - post.z) < 0.5)
    pieces.push(near.length)
  })
  expect([...wrong]).toEqual([])
  expect(seen).toEqual(new Set(["clap true", "sit false"]))
  expect(colors.size).toBeGreaterThan(2)
  expect(new Set(pieces)).toEqual(new Set([4]))
})

test("in the Ski Lodge, the fishing door closes the doorway, and is out of the way of whoever comes and goes with a fish", async () => {
  const { plan } = await loadRoom("skiLodge")
  const visitors = new Visitors(plan, ROOMS.skiLodge!)
  const fisher = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("fisher"))!
  const post = plan.spots.find(({ activity }) => activity === "fisher")!
  const { crowd, draw } = layer()
  const parts = new Bits(100)
  /** Whether a point is inside some box of the door. */
  const isInDoor = (point: THREE.Vector3) => {
    const boxes = parts.meshes.find(({ geometry }) => geometry.type === "BoxGeometry")!
    return Array.from({ length: boxes.count }, (_, i) => {
      const matrix = new THREE.Matrix4()
      boxes.getMatrixAt(i, matrix)
      return point.clone().applyMatrix4(matrix.invert())
    }).some(({ x, y, z }) => Math.max(Math.abs(x), Math.abs(y), Math.abs(z)) < 0.5)
  }
  const doorway = new THREE.Vector3(post.x, 0.9, -2.13 * post.scale)
  const seen = new Set<string>()
  watch(visitors, 90, () => {
    parts.clear()
    addRoomParts(parts, "skiLodge", visitors.clock, visitors)
    const open = doorAt(visitors.clock)
    if (open === 0 || open === 1) seen.add(`${open === 1 ? "open" : "closed"} ${isInDoor(doorway)}`)
    draw(visitors)
    if (currentStep(fisher)!.stay!.hidden || fisher.rest!.pose === "show") return
    const fish = crowd.bits.meshes.flatMap(drawn).filter(({ x, z }) => Math.hypot(x - post.x, z - fisher.toZ) < 0.5)
    for (const at of fish)
      for (const side of [-0.05, 0, 0.05])
        if (isInDoor(at.clone().setX(at.x + side))) seen.add("the fish is in the door")
  })
  expect(seen).toEqual(new Set(["closed true", "open false"]))
})

test("in the first picture of the Ski Lodge, games are under way and those on the bench clap for a fish", async () => {
  const { plan } = await loadRoom("skiLodge")
  const seen = new Set<string>()
  for (let i = 0; i < 20; i++)
    for (const walker of new Visitors(plan, ROOMS.skiLodge!).all) {
      const { stay } = currentStep(walker) ?? {}
      if (walker.rest?.pose === "ponder") seen.add(`plays ${stay!.discs !== undefined}`)
      if (walker.rest && /^(sit|fisher)/.test(walker.outing!.hangout.key)) seen.add(walker.rest.pose)
    }
  expect(seen).toEqual(new Set(["plays true", "clap", "show"]))
})

test("in the Ski Lodge, those who come in shake off the snow on the mat, one at a time", async () => {
  const { plan } = await loadRoom("skiLodge")
  const visitors = new Visitors(plan, ROOMS.skiLodge!)
  const { x, z } = plan.mat!
  const places = new Set<string>()
  const [shaken, cameIn] = [new Set<object>(), new Set<object>()]
  let most = 0
  watch(visitors, 900, () => {
    const all = visitors.all.filter(({ rest }) => rest?.pose === "shiver")
    most = Math.max(most, all.length)
    for (const { rest, toX, toZ } of all) {
      shaken.add(rest!)
      places.add(`${toX} ${toZ}`)
    }
    for (const { rest, outing, fromZ } of visitors.all)
      if (!rest && outing!.hangout.key !== AWAY && fromZ === plan.aisle[0]!.z) cameIn.add(outing!)
  })
  expect(most).toBe(1)
  expect(places).toEqual(new Set([`${x} ${z}`]))
  expect(cameIn.size).toBeGreaterThan(20)
  expect(shaken.size / cameIn.size).toBeGreaterThan(0.6)
})

/** Where the door is between the first two points inside its room, from 0 to 1. */
test.each([
  ["nightClub", 0.5],
  ["lighthouse", 0.82],
  ["giftShop", 0.41],
  ["undergroundPool", 0.6], // a second door, seen from behind it
] as const)(
  "in the %s, the door is out of the way of whoever comes and goes, and closed for nobody",
  async (room, share) => {
    const { plan } = await loadRoom(room)
    const visitors = new Visitors(plan, ROOMS[room]!)
    const { aisle, backDoor } = plan
    const ends = backDoor ? [backDoor, nearestOf(aisle, backDoor)] : [aisle[1]!, aisle[2]!]
    const [first, second] = ends.map(({ x, z }) => new THREE.Vector3(x, 0, z))
    const doorway = first!.lerp(second!, share)
    const at = { x: 0, y: 0, z: 0 }
    const cameBy = new Set<object>()
    const [alone, swings]: [number[], number[]] = [[], []]
    let closest = Infinity
    let before: THREE.Vector3 | undefined
    watch(visitors, 600, () => {
      const door = doorOf(room, visitors)
      let far = Infinity
      for (const walker of visitors.all) {
        if (walker.rest) continue
        visitors.locate(walker, at)
        if (at.y > 1) continue // on a gallery over it
        far = Math.min(far, dist(at, doorway))
        if (dist(at, doorway) < 0.3) cameBy.add(walker.outing!)
        closest = Math.min(closest, fromDoor(at, door))
      }
      const middle = door.getCenter(new THREE.Vector3())
      if (far > 1.5) alone.push(middle.distanceTo(doorway))
      swings.push(middle.distanceTo(before ?? middle))
      before = middle
    })
    expect(cameBy.size).toBeGreaterThan(20)
    expect(closest).toBeGreaterThan(0.17)
    expect(alone.length * STEP).toBeGreaterThan(100)
    expect(Math.max(...alone)).toBeLessThan(0.1)
    expect(Math.max(...swings)).toBeLessThan(4 * STEP) // it never jumps
  },
)

test("in the Ski Lodge, two toast marshmallows by the fire together", async () => {
  const { plan } = await loadRoom("skiLodge")
  const visitors = new Visitors(plan, ROOMS.skiLodge!)
  const counts = new Set<number>()
  let time = 0
  watch(visitors, 900, () => {
    const count = visitors.all.filter(({ rest }) => rest?.pose === "toast").length
    counts.add(count)
    if (count === 2) time += STEP
  })
  expect(Math.max(...counts)).toBe(2)
  expect(time).toBeGreaterThan(200)
})

test("in the Phone Office, a note goes from the reception to somebody at a desk without a jump, who then telephones", async () => {
  const { plan } = await loadRoom("phoneOffice")
  const visitors = new Visitors(plan, ROOMS.phoneOffice!)
  const doing = (activity: string) => visitors.all.find(({ outing }) => outing!.hangout.key.startsWith(activity))!
  const messenger = doing("messenger")
  const notes = (activity: string) => plan.spots.filter((spot) => spot.activity === activity).map(notesOf)
  const { crowd, draw } = layer()
  const boxes = crowd.bits.meshes.find(({ geometry }) => geometry.type === "BoxGeometry")
  const ways: THREE.Vector3[][] = []
  const callers = new Set<number>()
  const sinceGiven: number[] = []
  /** Who has been off the telephone for longest when the messenger sets out: two, if they sat down together. */
  let idlest: object[] = []
  const wentToIdlest = new Set<boolean>()
  let isCarrying = false
  watch(visitors, 900, () => {
    draw(visitors)
    const at = { x: 0, y: 0, z: 0 }
    visitors.locate(messenger, at)
    // Nobody else who has something square comes near the messenger.
    const note = drawn(boxes!).find((box) => Math.hypot(box.x - at.x, box.z - at.z) < 1.2 && box.y > 0.2)
    if (note && !isCarrying) {
      ways.push([])
      const atDesks = visitors.all.filter(({ rest, outing }) => rest && outing!.hangout.key.startsWith("desk"))
      const longest = Math.max(...atDesks.map(({ rest }) => rest!.time))
      idlest = atDesks.filter(({ rest }) => rest!.time === longest)
    }
    if (note) ways.at(-1)!.push(note)
    if (!note && isCarrying) {
      const [end] = ways.at(-1)!.slice(-1)
      const desk = notes("desk").findIndex((place) => end!.distanceTo(place as THREE.Vector3) < 0.15)
      const spot = plan.spots.filter(({ activity }) => activity === "desk")[desk]!
      const guest = visitors.all.find(({ rest, toX, toZ }) => rest && toX === spot.x && toZ === spot.z)
      callers.add(desk)
      wentToIdlest.add(idlest.includes(guest!))
      sinceGiven.push(guest!.rest!.time)
    }
    isCarrying = note !== undefined
  })
  expect(ways.length).toBeGreaterThan(20)
  expect(callers.size).toBeGreaterThan(2)
  expect([...wentToIdlest]).toEqual([true])
  const [start] = notes("operator")
  for (const way of ways.slice(0, -1)) {
    expect(way[0]!.distanceTo(start as THREE.Vector3)).toBeLessThan(0.15)
    // Farthest where the messenger runs around a corner.
    for (const [i, place] of way.slice(1).entries()) expect(place.distanceTo(way[i]!)).toBeLessThan(0.36)
  }
  expect(Math.max(...sinceGiven)).toBeLessThan(1)
})

test("in the Phone Office, the boss sleeps, starts up when its telephone rings, and answers that", async () => {
  const { plan } = await loadRoom("phoneOffice")
  const visitors = new Visitors(plan, ROOMS.phoneOffice!)
  const boss = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("boss"))!
  const poses: string[] = []
  watch(visitors, 60, () => poses.at(-1) !== boss.rest!.pose && poses.push(boss.rest!.pose))
  expect(poses.slice(0, 5)).toEqual(["doze", "gasp", "phone", "doze", "gasp"])
})

test("in the Phone Office, every telephone has its receiver on it or at the ear of whoever sits there", async () => {
  const { plan } = await loadRoom("phoneOffice")
  const visitors = new Visitors(plan, ROOMS.phoneOffice!)
  const seats = plan.spots.filter(({ activity }) => ["desk", "operator", "typist", "boss"].includes(activity))
  const [bits, receivers] = [new Bits(300), new PropLayer(model(), 20)]
  const last = new Map<object, THREE.Vector3>()
  const [wrong, seen] = [new Set<string>(), new Set<boolean>()]
  watch(visitors, 300, () => {
    receivers.clear()
    bits.clear()
    addRoomParts(bits, "phoneOffice", visitors.clock, visitors, receivers)
    const places = drawn(receivers.mesh)
    if (places.length !== seats.length) wrong.add("too many or too few")
    for (const seat of seats) {
      const place =
        places[AT_TELEPHONES.findIndex(({ x, z }) => dist({ x: x * 1.55, y: 0, z: z * 1.55 }, seat) < 0.01)]!
      const [before, far] = [last.get(seat), dist(place, seat)]
      last.set(seat, place)
      if (before && place.distanceTo(before) > 2.5 * STEP) wrong.add("it jumps")
      const sitter = visitors.all.find(({ rest, toX, toZ }) => rest && toX === seat.x && toZ === seat.z)
      const isUp = far < 0.3
      if (isUp && sitter?.rest!.pose !== "phone") wrong.add("nobody holds it")
      if (!sitter && Math.abs(far - 0.674) > 0.01) wrong.add("it isn't on its telephone")
      seen.add(isUp)
    }
  })
  expect([...wrong]).toEqual([])
  expect(seen.size).toBe(2)
})

/** How far from the first of some places the others are, at most. */
const spread = (places: THREE.Vector3[]) => Math.max(...places.map((place) => place.distanceTo(places[0]!)))

test("in the Phone Office, a receiver stays at the ear however whoever has it moves its head", async () => {
  const { plan } = await loadRoom("phoneOffice")
  const visitors = new Visitors(plan, ROOMS.phoneOffice!)
  const operator = visitors.all.findIndex(({ outing }) => outing!.hangout.key.startsWith("operator"))
  const { crowd, draw } = layer()
  const receivers = new PropLayer(model(), 20)
  const [atEar, inRoom]: THREE.Vector3[][] = [[], []]
  watch(visitors, 60, () => {
    draw(visitors)
    receivers.clear()
    addRoomParts(crowd.bits, "phoneOffice", visitors.clock, visitors, receivers, crowd.heads)
    const { time, pose } = visitors.all[operator]!.rest!
    if (pose !== "phone" || time < CALL.talks || time > CALL.hangsUp) return
    const [place] = drawn(receivers.mesh)
    const { x, y, z, tilt } = crowd.heads[operator]!
    inRoom!.push(place!)
    atEar!.push(
      place!
        .clone()
        .sub(new THREE.Vector3(x, y, z))
        .applyQuaternion(tilt!.clone().invert()),
    )
  })
  expect(atEar!.length).toBeGreaterThan(50)
  expect(spread(atEar!)).toBeLessThan(0.001)
  expect(spread(inRoom!)).toBeGreaterThan(0.02)
})

test("in the Phone Office, the red lamp shines while the reception's telephone rings, and at no other time", async () => {
  const { plan } = await loadRoom("phoneOffice")
  const visitors = new Visitors(plan, ROOMS.phoneOffice!)
  const operator = visitors.all.find(({ outing }) => outing!.hangout.key.startsWith("operator"))!
  const bits = new Bits(300)
  const flares = bits.meshes.find(({ geometry }) => geometry.type === "CircleGeometry")!
  const [shining, dark]: [number[], number[]] = [[], []]
  watch(visitors, 120, () => {
    bits.clear()
    addRoomParts(bits, "phoneOffice", visitors.clock, visitors)
    ;(flares.count > 0 ? shining : dark).push(operator.rest!.time)
  })
  expect(shining.length * STEP).toBeGreaterThan(5)
  expect(Math.max(...shining)).toBeLessThan(2.05)
  expect(Math.min(...dark.filter((time) => time > STEP))).toBeGreaterThan(1.95)
})

test("in the Phone Office, the doors open outward for whoever goes through them", async () => {
  const { plan } = await loadRoom("phoneOffice")
  const visitors = new Visitors(plan, ROOMS.phoneOffice!)
  const bits = new Bits(300)
  const boxes = bits.meshes.find(({ geometry }) => geometry.type === "BoxGeometry")
  const door = { x: -3.24 * 1.55, y: 0, z: plan.aisle[1]!.z }
  /** How far outside the wall whatever is farthest on the doors is. */
  const opened = () => {
    bits.clear()
    addRoomParts(bits, "phoneOffice", visitors.clock, visitors)
    const near = drawn(boxes!).filter((box) => dist(box, door) < 1.2)
    return Math.max(...near.map(({ x }) => door.x - x))
  }
  const at = { x: 0, y: 0, z: 0 }
  const [passing, others]: [number[], number[]] = [[], []]
  watch(visitors, 300, () => {
    const isPassing = visitors.all.some((walker) => {
      visitors.locate(walker, at)
      return !walker.rest && dist(at, door) < 0.2
    })
    ;(isPassing ? passing : others).push(opened())
  })
  expect(passing.length).toBeGreaterThan(10)
  expect(Math.min(...passing)).toBeGreaterThan(0.2)
  expect(Math.min(...others)).toBeLessThan(0.02)
})

const hasNewspaper = (guest: Walker) => currentStep(guest)?.gear === "newspaper"

/** The Book Room, how to find who does what there, and how to draw all of it. */
async function bookRoom() {
  const { plan } = await loadRoom("bookRoom")
  const visitors = new Visitors(plan, ROOMS.bookRoom)
  const { crowd } = layer()
  const bits = new Bits(300)
  return {
    plan,
    visitors,
    doing: (what: string) => visitors.all.filter(({ outing }) => outing!.hangout.key.startsWith(`${what} `)),
    /** How many boxes somebody has before it, of which newspapers and books are made. */
    boxesAt(who: Walker) {
      const boxes = crowd.bits.meshes.find(({ geometry }) => geometry.type === "BoxGeometry")!
      return drawn(boxes).filter(({ x, z }) => Math.hypot(x - who.toX, z - who.toZ) < 0.45).length
    },
    /** Where all folded newspapers are. */
    papers() {
      crowd.clear()
      crowd.draw(visitors, STEP)
      bits.clear()
      addRoomParts(bits, "bookRoom", visitors.clock, visitors)
      const [matrix, size] = [new THREE.Matrix4(), new THREE.Vector3()]
      return [crowd.bits, bits].flatMap(({ meshes }) => {
        const boxes = meshes.find(({ geometry }) => geometry.type === "BoxGeometry")!
        return drawn(boxes).filter((_, i) => {
          boxes.getMatrixAt(i, matrix)
          size.setFromMatrixScale(matrix)
          return Math.abs(size.x - 0.27) + Math.abs(size.z - 0.33) < 0.001
        })
      })
    },
  }
}

test("in the Book Room, a paper goes from the press to a guest who has waited for it, which reads it and leaves with it", async () => {
  const { visitors, doing } = await bookRoom()
  const press = visitors.press!
  const [seller] = doing("staff") as [Walker]
  const count = () => {
    const { gear, stay } = currentStep(seller)!
    // A stack is in the flippers of whoever fetches it, from when it has reached into the bin until it does so to the desk.
    const isWalking = seller.toX !== seller.fromX || seller.toZ !== seller.fromZ
    const hasStack = seller.rest ? seller.rest.time >= REACH.there !== !!stay?.puts : isWalking
    return press.inBin + press.onDesk + (gear === "papers" && hasStack ? PRINTS.stack : 0)
  }
  const first = count() - Math.floor(press.printed)
  const [waited, sold, readers, left] = [new Set<Walker>(), new Set<object>(), new Set<object>(), new Set<object>()]
  let [longest, isFull, without, deserted] = [0, 0, 0, 0]
  let wasThere = true
  watch(visitors, 1800, () => {
    const isWaited = doing("paper").some((guest) => (guest.rest?.time ?? 0) > STEP && !hasNewspaper(guest))
    if (wasThere && !seller.rest && isWaited && press.onDesk > 0) deserted++
    wasThere = seller.rest?.seconds === Infinity
    for (const guest of doing("paper")) {
      if (guest.rest) waited.add(guest)
      if (guest.rest && hasNewspaper(guest)) sold.add(guest.outing!)
      longest = Math.max(longest, guest.rest?.time ?? 0)
    }
    for (const guest of waited) {
      if (guest.outing!.hangout.key.startsWith("paper")) continue
      if (!hasNewspaper(guest)) without++
      if (guest.rest?.pose === "read") readers.add(guest.outing!)
      if (guest.outing!.hangout.key !== AWAY) continue
      left.add(guest.outing!)
      waited.delete(guest)
    }
    expect(press.inBin).toBeGreaterThanOrEqual(0)
    expect(press.inBin).toBeLessThanOrEqual(PRINTS.most)
    if (press.inBin === PRINTS.most) isFull += STEP
    expect(count()).toBe(first + Math.floor(press.printed) - sold.size) // none is lost or comes from nowhere
  })
  expect({ without, deserted }).toEqual({ without: 0, deserted: 0 })
  expect(Math.min(sold.size, left.size)).toBeGreaterThan(30)
  expect(readers.size).toBeGreaterThan(20)
  expect(longest).toBeLessThan(60)
  expect(isFull).toBeLessThan(700) // the press hardly ever stands still
})

test("in the Book Room, no newspaper vanishes or leaps, and they lie on the belts, in the bin and on the news desk", async () => {
  const { plan, visitors, papers, boxesAt } = await bookRoom()
  const seats = plan.spots.filter(({ activity }) => activity === "read")
  const surface = surfaceOf(trianglesOf("rooms/bookRoom"))
  /** Out of sight: under the cover, in the press, at the door, and open before whoever sits down with it or gets up. */
  const isHidden = ({ x, z }: THREE.Vector3) => {
    const isAt = (toX: number, toZ: number) => Math.hypot(x / 1.55 - toX, z / 1.55 - toZ) < 0.36
    const isRead = seats.some((seat) => Math.hypot(seat.x - x, seat.z - z) < 0.6)
    return isAt(-3.05, 0.55) || isAt(-1.8, 1.65) || z < -3.4 || isRead
  }
  const isCarried = ({ x, z }: THREE.Vector3) =>
    visitors.all.some((each) => {
      visitors.locate(each, at)
      return currentStep(each)?.gear && Math.hypot(at.x - x, at.z - z) < 0.4
    })
  const at = { x: 0, y: 0, z: 0 }
  /** How far one may get in a step: whoever carries it may turn around with it, and what changes hands does so at once. */
  const reach = (paper: THREE.Vector3) => (isCarried(paper) ? 0.6 + 2.2 * STEP : 0.08 + 1.7 * STEP)
  const jumps = (from: THREE.Vector3[], to: THREE.Vector3[]) =>
    from.filter((paper) => !isHidden(paper) && !to.some((each) => each.distanceTo(paper) < reach(paper)))
  let before = papers()
  const read: number[] = []
  const gaps = before.filter((paper) => !isHidden(paper)).map(({ x, y, z }) => y - surface([x, y, z], 0))
  expect(gaps.length).toBeGreaterThan(9)
  expect(Math.min(...gaps)).toBeGreaterThan(0)
  expect(Math.max(...gaps)).toBeLessThan(0.11) // the fifth of a pile
  watch(visitors, 600, () => {
    const now = papers()
    expect([...jumps(before, now), ...jumps(now, before)]).toEqual([])
    expect(Math.abs(now.length - before.length)).toBeLessThan(PRINTS.stack - 1) // no stack is in two places at once
    for (const each of visitors.all) if (hasNewspaper(each) && each.rest?.pose === "read") read.push(boxesAt(each))
    before = now
  })
  expect(Math.min(...read)).toBe(8) // both halves of an open newspaper, and no book as well
})

test("in the Book Room, the editor types one page after another, throws one into the basket and takes the next one to the press", async () => {
  const { plan, visitors, doing } = await bookRoom()
  const [editor] = doing("editor") as [Walker]
  const did: string[] = []
  watch(visitors, 300, () => {
    const { rest } = editor
    const now = rest?.pose === "reach" ? "brings it" : rest && rest.time % TYPING.ends > TYPING.lands ? "throws it" : ""
    if (now && did.at(-1) !== now) did.push(now)
  })
  expect(did.length).toBeGreaterThan(6)
  for (const [i, what] of did.entries()) expect(what).toBe(i % 2 ? "brings it" : "throws it")

  // The page grows on the typewriter, and the ball ends between the sides of the basket.
  const chair = plan.spots.find(({ activity }) => activity === "editor")!
  const surface = surfaceOf(trianglesOf("rooms/bookRoom"))
  const seen = (time: number, form: string) => {
    const bits = new Bits(30)
    addHeld(bits, "type", time, chair)
    return drawn(bits.meshes.find(({ geometry }) => geometry.type === form)!)
  }
  expect(seen(TYPING.torn - 1, "BoxGeometry").length).toBeGreaterThan(seen(TYPING.torn - 8, "BoxGeometry").length + 2)
  const [{ x, y, z }] = seen(1, "BoxGeometry") as [THREE.Vector3]
  expect(Math.abs(y - surface([x, y, z], 0.05))).toBeLessThan(0.08)
  const [ball] = seen(TYPING.lands - 0.001, "SphereGeometry") as [THREE.Vector3]
  for (const side of [-0.144, 0.144]) {
    const rim = surface([ball.x + side, 1, ball.z], 0)
    expect(rim).toBeGreaterThan(ball.y)
    expect(rim).toBeLessThan(ball.y + 0.3)
  }
})

test("in the Book Room, a story is told to two or three, who are startled at the same moment, clap, and stay until it is over", async () => {
  const { visitors, doing } = await bookRoom()
  const [teller] = doing("tell") as [Walker]
  const listeners = () => doing("listen").filter(({ rest }) => rest)
  let [stories, before, fewest, early, again] = [0, listeners(), 3, 0, 0]
  let seats = new Map<Walker, string>()
  const poses = new Set<string>()
  expect(teller.rest!.time).toBeGreaterThan(STORY.begins) // from the first picture on
  watch(visitors, 1800, () => {
    const { time } = teller.rest!
    const now = listeners()
    if (time > STORY.begins + STEP && time < STORY.over - STEP) {
      fewest = Math.min(fewest, now.length)
      early += before.filter((each) => !now.includes(each)).length
      poses.add([...new Set(now.map(({ rest }) => rest!.pose))].join(" and "))
    }
    if (time < STEP / 2 && before.length > 1) stories++
    before = now
    for (const each of doing("listen")) if (seats.has(each) && seats.get(each) !== each.outing!.hangout.key) again++
    seats = new Map(doing("listen").map((each) => [each, each.outing!.hangout.key]))
  })
  expect({ fewest, early, again }).toEqual({ fewest: 2, early: 0, again: 0 }) // nobody only changes places
  expect(poses).toEqual(new Set(["sit", "gasp", "clap"])) // never one thing and another
  expect(stories).toBeGreaterThan(15)
})

test("in the Book Room, every board for Mancala has two seats, across from each other", async () => {
  const { plan, games } = await loadRoom("bookRoom")
  const seats = plan.spots.filter(({ activity }) => activity === "game")
  expect(games).toHaveLength(4)
  for (const board of games) {
    const near = seats.filter((seat) => dist(seat, board) < 0.56)
    expect(near).toHaveLength(2)
    for (const { x, z, heading } of near)
      expect(Math.cos(heading - Math.atan2(board.x - x, board.z - z))).toBeCloseTo(1)
  }
})

test("in the Book Room, whoever is up in the office has come by the slope, and doesn't wade through its floor", async () => {
  const { visitors } = await bookRoom()
  const at = { x: 0, y: 0, z: 0 }
  const heights: number[] = []
  watch(visitors, 900, () => {
    for (const walker of visitors.all) {
      visitors.locate(walker, at)
      if (at.x < 0 && at.z < -1.3) heights.push(at.y)
    }
  })
  expect(heights.length * STEP).toBeGreaterThan(600) // so many seconds, of all of them together
  expect(Math.min(...heights)).toBeGreaterThan(0.4)
})

/** The Surf Shop with guests who do only these things there. */
async function surfShopFor(...only: Activity[]) {
  const { plan } = await loadRoom("surfShop")
  return new Visitors(plan, { ...ROOMS.surfShop!, visits: only.map((each) => [each]) })
}

test("in the Surf Shop, a whole class surfs in step, and one after another falls into the sand and climbs back on", async () => {
  const { plan } = await loadRoom("surfShop")
  const visitors = await surfShopFor("surf")
  const at = (walker: Walker) => {
    const here = { x: 0, y: 0, z: 0 }
    visitors.locate(walker, here)
    return here
  }
  const boards = visitors.all.filter(({ outing }) => /^(surf|coach)/.test(outing!.hangout.key)).map(({ toY }) => toY)
  const onBoard = Math.min(...boards)
  const falls: Walker[] = []
  const last = new Map<Walker, Point3>()
  const seen = new Set<string>()
  let [farthest, highest, late] = [0, 0, 0]
  watch(visitors, 400, () => {
    const all = visitors.all.filter(({ rest, outing }) => rest && /^(surf|coach)/.test(outing!.hangout.key))
    const down = all.filter(({ rest }) => rest!.pose === "nap")
    expect(down.length).toBeLessThan(2)
    for (const walker of down) {
      expect(walker.toY).toBeCloseTo(0)
      const others = all.filter((other) => other !== walker)
      expect(Math.min(...others.map((other) => dist(at(other), at(walker))))).toBeGreaterThan(0.4)
      expect(Math.min(...plan.spots.map((spot) => dist(spot, at(walker))))).toBeGreaterThan(0.3) // beside its board
      if (falls.at(-1) !== walker) falls.push(walker)
    }
    for (const pose of ["belly", "board"] as const) {
      const doing = all.filter(({ rest }) => rest!.pose === pose)
      if (doing.length === 0) continue
      // But for those who have come too late for this lesson.
      const others = all.filter((walker) => !doing.includes(walker))
      for (const { rest } of others) expect(rest!.pose).toBe("stand")
      late += others.length
      if (doing.length === 4) seen.add(pose)
      for (const { toY } of doing) expect(toY).toBeGreaterThan(onBoard - 0.01)
    }
    for (const { rest, toY } of all) if (rest!.pose === "hop") highest = Math.max(highest, toY - onBoard)
    for (const walker of visitors.all) {
      const [before, now] = [last.get(walker), at(walker)]
      if (before && all.includes(walker)) farthest = Math.max(farthest, dist(before, now))
      last.set(walker, now)
    }
  })
  expect(farthest).toBeLessThan(0.45) // nobody jumps from place to place
  expect(highest).toBeGreaterThan(0.15)
  expect(late).toBeGreaterThan(20)
  expect([...seen].toSorted()).toEqual(["belly", "board"])
  expect(falls.length).toBeGreaterThan(8)
  expect(new Set(falls).size).toBeGreaterThan(2)
})

test("in the Surf Shop, all go under a bar that gets lower, and one knocks it down and puts it up again", async () => {
  const visitors = await surfShopFor("limbo")
  const { crowd } = layer()
  const under = new Map<number, number>()
  const stance = { ...STANDING }
  let [lowest, falls, isDown] = [Infinity, 0, false]
  /** When somebody was last under the bar or on the way there or back. */
  let goes = 0
  let longest = 0
  const poses = new Set<string>()
  watch(visitors, 400, () => {
    const inGame = visitors.all.filter(({ rest, outing }) => rest && outing!.hangout.key.startsWith("limbo"))
    for (const { rest } of inGame) poses.add(rest!.pose)
    if (inGame.some(({ rest, toZ }) => rest!.pose === "limbo" || Math.abs(toZ - BAR.z) < 0.3)) goes = visitors.clock
    if (inGame.some(({ rest }) => rest!.pose === "applaud")) longest = Math.max(longest, visitors.clock - goes)
    crowd.clear()
    addRoomParts(crowd.bits, "surfShop", visitors.clock, visitors)
    crowd.show()
    const bar = crowd.bits.meshes.flatMap(drawn).filter(({ x, z }) => Math.hypot(x - BAR.x, z - BAR.z) < 0.4)
    expect(bar.length).toBeGreaterThan(0)
    const high = bar[0]!.y
    lowest = Math.min(lowest, high)
    if (high < 0.05 && !isDown) falls++
    isDown = high < 0.05
    const going = visitors.all.filter(({ rest }) => rest?.pose === "limbo")
    expect(going.length).toBeLessThan(2) // one at a time
    for (const walker of going) {
      const along = Math.abs(walker.toX - BAR.x)
      if (along > 0.05) continue
      const { rest } = walker
      const time = visitors.clock - currentStep(walker)!.stay!.offset!
      POSES.limbo(time, Object.assign(stance, STANDING))
      expect(rest!.pose).toBe("limbo")
      // Leaning back, all of it but a hat is lower than the bar.
      expect(Math.cos(stance.bow) * 0.46).toBeLessThan(high)
      const round = HEIGHTS.findIndex((each) => Math.abs(each - high) < 0.01)
      under.set(round, (under.get(round) ?? 0) + 1)
    }
  })
  expect([...under.keys()].toSorted()).toEqual([0, 1, 2, 3])
  expect(falls).toBeGreaterThan(4)
  expect(longest).toBeLessThan(1.5) // nobody claps for an empty bar
  expect([...poses].toSorted()).toEqual(["applaud", "lift", "limbo", "stand", "stoop", "walk"])
  expect(lowest).toBeLessThan(0.05)
})

test("in the Surf Shop, whoever is in a hammock lies in its cloth and sways with it", async () => {
  const visitors = await surfShopFor("hammock")
  const { pieces } = await loadRoom("surfShop")
  const hammocks = [pieces["hammock1"]!, pieces["hammock2"]!]
  const stance = { ...STANDING }
  const places: number[] = []
  /** Where in the cloth each has lain down. */
  const lain = new Map<unknown, THREE.Vector3>()
  watch(visitors, 90, () => {
    movePieces("surfShop", pieces, visitors.clock, visitors)
    for (const { rest, outing, toX, toY, toZ } of visitors.all) {
      if (!rest || !outing!.hangout.key.startsWith("hammock")) continue
      POSES[rest.pose](rest.time, Object.assign(stance, STANDING))
      expect(Math.abs(stance.bow)).toBeGreaterThan(1.2)
      if (rest.time < 1) continue // the cloth still gives way
      const at = new THREE.Vector3(toX, toY, toZ)
      const [cloth] = hammocks.toSorted((a, b) => a.position.distanceTo(at) - b.position.distanceTo(at))
      cloth!.updateMatrixWorld()
      const [hit] = new THREE.Raycaster(at.clone().setY(9), new THREE.Vector3(0, -1, 0)).intersectObject(cloth!)
      expect(Math.abs(toY - hit!.point.y - 0.02)).toBeLessThan(0.04)
      if (cloth === hammocks[0]) places.push(toX)
      const inCloth = cloth!.worldToLocal(at)
      if (!lain.has(rest)) lain.set(rest, inCloth)
      expect(inCloth.distanceTo(lain.get(rest)!)).toBeLessThan(0.01)
    }
  })
  expect(lain.size).toBeGreaterThan(2)
  expect(Math.max(...places) - Math.min(...places)).toBeGreaterThan(0.08)
})

test("in the Attic, whoever is on the rocking horse sits in its saddle all the time, and rocks with it", async () => {
  const { plan, pieces } = await loadRoom("attic")
  const visitors = new Visitors(plan, { ...ROOMS.attic!, visits: [["rockingHorse"]] })
  const [horse, at] = [pieces["horse"]!, { x: 0, y: 0, z: 0 }]
  const tipped: number[] = []
  let [saddle, last]: (THREE.Vector3 | undefined)[] = []
  watch(visitors, 120, () => {
    movePieces("attic", pieces, visitors.clock, visitors)
    const rider = visitors.all.find(({ rest }) => rest?.pose === "rock")
    if (!rider?.rest!.time) return void (last = undefined) // none, or one that just lands in the saddle
    visitors.locate(rider, at)
    const here = new THREE.Vector3(at.x, at.y, at.z)
    expect(here.distanceTo(last ?? here)).toBeLessThan(0.06) // it never jumps
    last = here
    horse.updateMatrixWorld()
    const onHorse = horse.worldToLocal(here.clone())
    saddle ??= onHorse
    expect(onHorse.distanceTo(saddle)).toBeLessThan(0.005)
    tipped.push(here.x)
  })
  expect(Math.max(...tipped) - Math.min(...tipped)).toBeGreaterThan(0.12)
})

test("in the Attic, of two over the treasure map one follows the trail while the other one wonders", async () => {
  const { plan } = await loadRoom("attic")
  const visitors = new Visitors(plan, { ...ROOMS.attic!, visits: [["treasureMap"]] })
  /** Which flipper each of the two has up, as both follow the trail with the left one. */
  const seen = new Set<string>()
  watch(visitors, 120, () => {
    const two = visitors.all.filter(({ rest }) => rest?.pose === "plot")
    if (two.length < 2) return
    const up = two.map((one) => {
      const stance = { ...STANDING }
      POSES.plot(visitors.clock - currentStep(one)!.stay!.offset!, stance)
      return stance.leftForward > 1 ? "trail" : stance.rightForward > 1 ? "chin" : ""
    })
    if (!up.includes("")) seen.add(up.join())
  })
  expect([...seen].toSorted()).toEqual(["chin,trail", "trail,chin"])
})

test("in the Surf Shop, breakers roll in below the hatch, a mobile turns, and empty hammocks hang shallower in the wind", async () => {
  const { plan, pieces } = await loadRoom("surfShop")
  const visitors = new Visitors(plan, { ...ROOMS.surfShop!, visits: [["hammock"]] })
  const [hammock, mobile, wave] = [pieces["hammock1"]!, pieces["mobile"]!, pieces["wave1"]!]
  /** After so many seconds, with those guests: how the three are. */
  const seenAt = (time: number, all: readonly Walker[] = []) => {
    movePieces("surfShop", pieces, time, { all: [...all], lounge: undefined })
    const { y: deep } = hammock.scale
    return { deep, sway: hammock.quaternion.z, turn: mobile.rotation.y, far: wave.position.z, high: wave.scale.y }
  }
  const pictures = Array.from({ length: 240 }, (_, i) => seenAt(i / 10))
  const rangeOf = (of: keyof (typeof pictures)[number]) => {
    const all = pictures.map((each) => each[of])
    return Math.max(...all) - Math.min(...all)
  }
  expect(rangeOf("turn")).toBeGreaterThan(1)
  expect(rangeOf("sway")).toBeGreaterThan(0.02)
  expect(rangeOf("far")).toBeGreaterThan(1.5)
  expect(rangeOf("high")).toBeGreaterThan(0.8)
  // It comes nearer all the time, but for when it is flat and starts again far out.
  const starts = pictures.slice(1).filter(({ far }, i) => far < pictures[i]!.far)
  expect(Math.max(...starts.map(({ high }) => high))).toBeLessThan(0.1)
  // Whoever opens the room again sees at once who lies there now, also with less motion, when the clock stands still.
  const empty = seenAt(0).deep
  expect(empty).toBeLessThan(0.95)
  const guest = visitors.all.filter(({ outing }) => outing!.hangout.key.startsWith("hammock"))
  expect(guest).toHaveLength(2)
  expect(seenAt(0, guest).deep).toBe(1)
})

test.each(["surfShop", "coffeeShop", "rooftop"] as const)(
  "in the %s, whoever orders gets a drink, and a seat for it",
  async (room) => {
    const { plan } = await loadRoom(room)
    const visits = ROOMS[room]!.visits.filter((visit) => visit.includes("order"))
    const visitors = new Visitors(plan, { ...ROOMS[room]!, visits })
    const last = new Map<Walker, string>()
    const next: string[] = []
    watch(visitors, 1200, () => {
      for (const walker of visitors.all) {
        const doing = walker.outing!.hangout.key.split(" ")[0]!
        // But for those who are there when the room opens, who can find both seats taken by others who are there already.
        if (last.get(walker) === "order" && doing !== "order" && visitors.clock > 30) next.push(doing)
        last.set(walker, doing)
      }
    })
    expect(next.length).toBeGreaterThan(20)
    expect(new Set(next)).toEqual(new Set(["drink"]))
  },
)

test("in the Surf Shop, whoever builds a sandcastle soon has a friend who helps", async () => {
  const visitors = await surfShopFor("dig", "build", "browse")
  let [together, alone] = [0, 0]
  watch(visitors, 1200, () => {
    const poses = visitors.all.flatMap(({ rest, outing }) =>
      rest && /^(dig|build)/.test(outing!.hangout.key) ? [rest.pose] : [],
    )
    if (poses.length === 2) together++
    if (poses.length === 1) alone++
    expect(["", "dig", "decorate", "decorate,dig"]).toContain(poses.toSorted().join())
  })
  expect(together).toBeGreaterThan(3 * alone)
  expect(together).toBeGreaterThan(1200)
})
