import { expect, test } from "vitest"
import { type Activity, activityEntry } from "../../src/sim/rooms"
import { type RoomPlan, type Visitor, Visitors } from "../../src/sim/visitors"

const spot = (activity: Activity, x: number, z: number) => ({ activity, x, y: 0, z, heading: 1, scale: 1 })

/** A door at the back, a counter on the left, two tables on the right, and a place to sing at the front. */
const room: RoomPlan = {
  aisle: [
    { x: 0, y: 0, z: -5 },
    { x: 0, y: 0, z: 0 },
    { x: 0, y: 0, z: 3 },
  ],
  spots: [spot("staff", -2, 0), spot("order", -1, 0), spot("eat", 1, 0), spot("eat", 1, 1), spot("sing", 0, 6)],
}

/** Runs the room in small steps and calls `look` after each. */
function watch(visitors: Visitors, seconds: number, look: () => void) {
  for (let time = 0; time < seconds; time += 0.05) {
    visitors.advance(0.05)
    look()
  }
}

/** What one penguin does during a visit, in order, with the item it carries on the way to each. */
function follow(visits: Activity[][], seconds: number): string[] {
  const visitors = new Visitors(room, visits, 1)
  const guest = visitors.all.find(({ activity }) => activity !== "staff")!
  const diary: string[] = []
  const note = (entry: string) => {
    if (diary.at(-1) !== entry) diary.push(entry)
  }
  watch(visitors, seconds, () => {
    if (guest.isOutside) note("outside")
    else note(guest.activity ?? `walks${guest.item ? ` with ${guest.item}` : ""}`)
  })
  return diary
}

test("a guest walks in, orders, carries a pizza to a table, eats it and leaves", () => {
  const visit = ["walks", "order", "walks with pizza", "eat", "walks", "outside"]
  expect(follow([["order", "eat"]], 60).slice(0, visit.length)).toEqual(visit)
})

test("no two penguins use the same spot, and things without a free spot are skipped", () => {
  const visitors = new Visitors(room, [["order", "eat"], ["eat", "order"], ["sing"]], 12)
  const eaten = new Set<Visitor>()
  watch(visitors, 300, () => {
    const spots = visitors.all.flatMap(({ spot: taken }) => taken ?? [])
    expect(new Set(spots).size).toBe(spots.length)
    for (const visitor of visitors.all) if (visitor.activity === "eat") eaten.add(visitor)
  })
  expect(eaten.size).toBeGreaterThan(2) // more than there are tables, so they take turns
})

test("staff stay where they are", () => {
  const visitors = new Visitors(room, [["order"]], 3)
  const staff = visitors.all.filter(({ activity }) => activity === "staff")
  expect(staff).toHaveLength(1)
  watch(visitors, 120, () => expect(staff[0]).toMatchObject({ activity: "staff", x: -2, z: 0 }))
})

test("a room is busy from the start, with one guest just coming in", () => {
  const { all } = new Visitors(room, [["eat"]], 3)
  expect(all.filter(({ activity }) => activity === "eat")).toHaveLength(2)
  expect(all.filter(({ isOutside }) => isOutside)).toHaveLength(1)
  for (const { busyFor } of all) expect(busyFor).toBeLessThan(activityEntry("eat").seconds)
})

test("guests take the stairs, instead of a shortcut through the air to the floor above", () => {
  const plan: RoomPlan = {
    aisle: [
      { x: 0, y: 0, z: 0 },
      { x: 8, y: 0, z: 0 },
      { x: 8, y: 2, z: 3 },
      { x: 0, y: 2, z: 3 },
    ],
    spots: [spot("sing", 4, 0), { ...spot("lookout", 0, 0.5), y: 2 }], // a stage, and a balcony right above the door
  }
  const visitors = new Visitors(plan, [["lookout", "sing"]], 1)
  const guest = visitors.all[0]!
  const offTheStairs = new Set<number>()
  watch(visitors, 120, () => {
    if (guest.x < 7.9) offTheStairs.add(guest.y)
  })
  expect([...offTheStairs].toSorted()).toEqual([0, 2]) // only ever at the height of a floor
})
