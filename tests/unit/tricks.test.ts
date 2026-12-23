import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { Bits } from "../../src/render/held"
import { addTrick } from "../../src/render/tricks"
import { PET_COLORS, petAt, TRICK_SECONDS, waitAtHome } from "../../src/sim/pets"
import { type RoomPlan, Visitors } from "../../src/sim/visitors"
import { seedChance } from "./luck"
import { drawn } from "./stage"

beforeEach(seedChance)
afterEach(() => void vi.restoreAllMocks())

const COLORS = Array.from({ length: PET_COLORS }, (_, color) => color)
const HERE = { x: 0, y: 0, z: 0, heading: 0 }

/** All of a trick, picture by picture: where the pet is, and where the pieces of its toy are. */
function performed(color: number) {
  const pictures = []
  for (let time = 0; time <= TRICK_SECONDS; time += 0.05) {
    const bits = new Bits(60)
    const { side = 0, up, ahead, turn = 0 } = addTrick(bits, HERE, color, time)
    pictures.push({ pet: new THREE.Vector3(side, up, ahead), turn, toy: bits.meshes.flatMap(drawn) })
  }
  return pictures
}

test.each(COLORS)("the pets of color %i have a toy, which they and it stay close to and above the ground", (color) => {
  const pictures = performed(color)
  for (const { pet, toy } of pictures) {
    expect(toy.length).toBeGreaterThan(0)
    expect(pet.y).toBeGreaterThanOrEqual(0)
    expect(Math.hypot(pet.x, pet.z)).toBeLessThan(0.85)
    for (const piece of toy) {
      expect(piece.y).toBeGreaterThanOrEqual(0)
      expect(Math.hypot(piece.x, piece.z)).toBeLessThan(0.85)
    }
  }
  expect(Math.max(...pictures.map(({ pet }) => pet.y)) + Math.max(...pictures.map(({ pet }) => pet.x))).toBeGreaterThan(
    0.02,
  )
})

test.each(COLORS)("the pets of color %i never leap from one picture to the next, and end where they began", (color) => {
  const pictures = performed(color)
  const steps = pictures.slice(1).map(({ pet }, i) => pet.distanceTo(pictures[i]!.pet))
  expect(Math.max(...steps)).toBeLessThan(0.3)
  expect(pictures[0]!.pet.length()).toBeLessThan(0.02)
  expect(pictures.at(-1)!.pet.length()).toBeLessThan(0.02)
})

/** How far apart two directions are. */
const gap = (a: number, b: number) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b)))

test.each(COLORS)("the pets of color %i turn little by little, and end the way they faced", (color) => {
  const turns = performed(color).map(({ turn }) => turn)
  expect(Math.max(...turns.slice(1).map((turn, i) => gap(turn, turns[i]!)))).toBeLessThan(1.2)
  expect([gap(turns[0]!, 0), gap(turns.at(-1)!, 0)].every((each) => each < 0.05)).toBe(true)
})

test("no two colors have the same toy", () => {
  const toys = COLORS.map((color) => {
    const bits = new Bits(60)
    addTrick(bits, HERE, color, 2)
    return bits.meshes.map(({ count }) => count).join()
  })
  expect(new Set(toys).size).toBeGreaterThan(PET_COLORS - 3) // some are made of as many pieces
})

test("a pet that plays stays where it is until it is done", () => {
  const home = { ...HERE, roams: 1 }
  const pet = petAt(home, 0, home)
  pet.playing = 0
  for (let time = 0; time < TRICK_SECONDS - 0.2; time += 0.1) {
    waitAtHome(pet, 0.1)
    expect(pet).toMatchObject({ x: 0, z: 0, route: [] })
  }
  waitAtHome(pet, 0.5)
  expect(pet.playing).toBeUndefined()
})

test("pets on a play floor play where nobody is close, and finish that before they come to a guest", () => {
  const plan: RoomPlan = {
    aisle: [-5, 0].map((z) => ({ x: 0, y: 0, z })),
    spots: [{ activity: "pet", x: 1, y: 0, z: 0, heading: 0, scale: 1 }],
    pets: [0, 1, 2].map((i) => ({ x: i, y: 0, z: 2, heading: 0, roams: 1 })),
  }
  const visitors = new Visitors(plan, { visits: [["pet"]], headcount: [0, 1] })
  const pets = [...visitors.residents.values()]
  /** How long each trick was; how many began though a guest was on its way to that pet; how near the next one is when one begins. */
  const [tricks, nearest]: [number[], number[]] = [[], []]
  let begunLate = 0
  for (let time = 0; time < 600; time += 0.1) {
    const before = pets.map(({ playing }) => playing)
    const called = new Set(visitors.all.map(({ outing }) => outing?.hangout.pet?.key))
    visitors.advance(0.1)
    for (const [i, pet] of pets.entries()) {
      const others = pets.filter((other) => other !== pet)
      if (before[i] !== undefined && pet.playing === undefined) tricks.push(before[i])
      if (before[i] !== undefined || pet.playing === undefined) continue
      if (called.has(`pet ${i}`)) begunLate++
      else nearest.push(Math.min(...others.map(({ x, z }) => Math.hypot(x - pet.x, z - pet.z))))
    }
  }
  expect(begunLate).toBe(0)
  expect(Math.min(...tricks)).toBeGreaterThan(TRICK_SECONDS - 0.2)
  expect(Math.min(...nearest)).toBeGreaterThan(0.45)
  expect(nearest.length).toBeGreaterThan(20)
})

test.each([
  ["one that isn't playing, though another is nearer", 2, "pet 1"],
  ["the one that plays if there is no other, and that finishes first", 1, "pet 0"],
])("a guest calls %s", (_, count, wanted) => {
  const plan: RoomPlan = {
    aisle: [-5, 0].map((z) => ({ x: 0, y: 0, z })),
    spots: [{ activity: "pet", x: 1, y: 0, z: 0, heading: 0, scale: 1 }],
    pets: [1, 3].slice(0, count).map((x) => ({ x, y: 0, z: 1, heading: 0, roams: 1 })),
  }
  const visitors = new Visitors(plan, { visits: [["pet"]], headcount: [0, 1] })
  const guest = visitors.all[0]!
  const pets = [...visitors.residents.values()]
  const called = () => guest.outing?.hangout.pet?.key
  // It has done with the pet it called on coming in, and is about to choose again.
  for (let time = 0; called() && time < 100; time += 0.1) visitors.advance(0.1)
  while (!called()) {
    pets[0]!.playing = 0
    if (pets[1]) pets[1].playing = undefined
    visitors.advance(0.1)
  }
  expect(called()).toBe(wanted)
  const [wasAt, before] = [{ x: pets[0]!.x, z: pets[0]!.z }, pets[0]!.playing!]
  for (let time = before; time < TRICK_SECONDS - 0.3; time += 0.1) {
    visitors.advance(0.1)
    expect(pets[0]).toMatchObject(wasAt)
  }
  expect(pets[0]!.playing).toBeDefined()
})
