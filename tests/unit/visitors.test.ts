import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { currentStep, standingAt, type Walker } from "../../src/sim/cast"
import { TURNS } from "../../src/sim/pose"
import { type Activity, activityEntry } from "../../src/sim/rooms"
import { AWAY, type RoomPlan, Visitors } from "../../src/sim/visitors"
import { seedChance } from "./luck"

beforeEach(seedChance)
afterEach(() => void vi.restoreAllMocks())

const spot = (activity: Activity, x: number, z: number) => ({ activity, x, y: 0, z, heading: 1, scale: 1 })

/** A door at the back, a counter on the left, two tables on the right, and a place to sing at the front. */
const room: RoomPlan = {
  aisle: [
    { x: 0, y: 0, z: -5 },
    { x: 0, y: 0, z: 0 },
    { x: 0, y: 0, z: 3 },
  ],
  spots: [spot("staff", -2, 0), spot("order", -1, 0), spot("eat", 1, 0), spot("eat", 1, 1), spot("sing", 0, 6)],
  pets: [],
}

/** A room with so many guests all the time, or as many as fit. */
const opened = (visits: Activity[][], guests: number, plan = room) =>
  new Visitors(plan, { visits, headcount: [guests, guests] })

/** Runs the room in small steps and calls `look` after each. */
function watch(visitors: Visitors, seconds: number, look: () => void) {
  for (let time = 0; time < seconds; time += 0.05) {
    visitors.advance(0.05)
    look()
  }
}

/** What a penguin is busy with, if it isn't on its way. */
const busyWith = ({ rest, outing }: Walker) => rest && outing!.hangout.key.split(" ")[0]

const isStaff = (walker: Walker) => busyWith(walker) === "staff"

test("a guest walks in, orders, carries a pizza to a table, eats it and leaves", () => {
  const visitors = opened([["order", "eat"]], 1)
  const guest = visitors.all.find((walker) => !isStaff(walker))!
  const diary: string[] = []
  watch(visitors, 120, () => {
    const gear = currentStep(guest)?.gear
    const entry = busyWith(guest) ?? `walks${gear ? ` with ${gear}` : ""}`
    if (diary.at(-1) !== entry) diary.push(entry)
  })
  const visit = ["walks", "order", "walks with pizza", "eat", "walks", AWAY]
  expect(diary.slice(0, visit.length)).toEqual(visit)
})

test("a guest that hasn't been at the counter carries no food to its table, not even on the last stretch", () => {
  const visitors = opened([["eat"]], 1)
  const guest = visitors.all.find((walker) => !isStaff(walker))!
  const seen = new Set<string>()
  watch(visitors, 120, () => {
    const isWalking = guest.toX !== guest.fromX || guest.toZ !== guest.fromZ
    if (guest.rest || isWalking) seen.add(`${busyWith(guest) ?? "walks"} ${currentStep(guest)?.gear}`)
  })
  expect(seen).toEqual(new Set(["walks undefined", "eat pizza", `${AWAY} undefined`]))
})

test("guests who meet in the aisle keep to the right, and stand in the middle of their spots", () => {
  const visitors = opened([["order", "eat"]], 3)
  const [walking, resting]: [number[], number[]] = [[], []]
  watch(visitors, 200, () => {
    for (const { rest, asideX, asideZ } of visitors.all)
      if (!rest) walking.push(Math.hypot(asideX, asideZ))
      else if (rest.time > 1) resting.push(Math.hypot(asideX, asideZ))
  })
  expect(Math.max(...walking)).toBeCloseTo(0.13)
  expect(Math.max(...resting)).toBeCloseTo(0)
})

test("three side by side on ways that come together don't wait for each other for good", () => {
  const visitors = opened([["eat"]], 1)
  // Each is a little behind one of the others, seen the way those two go.
  const all = [
    [0.13, 0.03, -0.2],
    [-0.18, -0.01, 0],
    [0.14, -0.05, 0.2],
  ].map(([x, z, heading]) => {
    const [right, along] = [Math.cos(heading!), Math.sin(heading!)]
    const to = { x: x! + along * 5, y: 0, z: z! + right * 5 }
    const outing = { hangout: { key: "", steps: [to], pets: false }, step: 0 }
    const going = { asideX: -right * 0.13, asideZ: along * 0.13, toX: to.x, toZ: to.z, length: 5, outing }
    return Object.assign(standingAt(x!, 0, z!, heading!, "walk"), going)
  })
  visitors.all = [...all]
  watch(visitors, 4, () => {})
  for (const { walked } of all) expect(walked).toBeGreaterThan(2)
})

test("nobody eats who couldn't order, and nobody orders again who has already eaten", () => {
  const visitors = opened([["order", "eat"]], 5)
  const diaries = new Map<Walker, string[]>()
  watch(visitors, 400, () => {
    for (const guest of visitors.all.filter((walker) => !isStaff(walker))) {
      const diary = diaries.get(guest) ?? []
      diaries.set(guest, diary)
      const entry = busyWith(guest)
      if (entry && diary.at(-1) !== entry) diary.push(entry)
    }
  })
  const visits = [...diaries.values()].flatMap((diary) =>
    diary
      .join(" ")
      .split(AWAY)
      .slice(1, -1)
      .map((visit) => visit.trim()),
  )
  expect(new Set(visits)).toEqual(new Set(["order eat"])) // nobody orders without a seat to eat
  // Those who were there from the start only had the rest of their visit before them.
  for (const [first, second] of diaries.values()) expect(`${first} ${second}`).not.toBe("eat order")
})

test("no two penguins use the same spot, and things without a free spot are skipped", () => {
  const visitors = opened([["order", "eat"], ["eat", "order"], ["sing"]], 12)
  const eaten = new Set<Walker>()
  watch(visitors, 300, () => {
    const busy = visitors.all.filter((walker) => walker.rest && busyWith(walker) !== AWAY)
    expect(new Set(busy.map(({ toX, toZ }) => `${toX},${toZ}`)).size).toBe(busy.length)
    for (const walker of busy) if (busyWith(walker) === "eat") eaten.add(walker)
  })
  expect(eaten.size).toBeGreaterThan(2) // more than there are tables, so they take turns
})

test("staff stay where they are", () => {
  const visitors = opened([["order"]], 3)
  const staff = visitors.all.filter(isStaff)
  expect(staff).toHaveLength(1)
  watch(visitors, 120, () => {
    expect(isStaff(staff[0]!)).toBe(true)
    expect(staff[0]).toMatchObject({ toX: -2, toZ: 0 })
  })
})

test("a room is busy from the start, with one guest just coming in", () => {
  const { all } = opened([["eat"]], 3)
  const eating = all.filter((walker) => busyWith(walker) === "eat")
  expect(eating).toHaveLength(2)
  for (const { rest } of eating) expect(rest!.time).toBeLessThan(activityEntry("eat").seconds)
  expect(all.filter(({ rest }) => !rest)).toHaveLength(1)
})

test("there are never fewer guests in a room for long than it says, nor ever more, and some come and go", () => {
  const plan = { ...room, spots: Array.from({ length: 12 }, (_, i) => spot("chat", 2 + (i % 4), Math.floor(i / 4))) }
  const visitors = new Visitors(plan, { visits: [["chat"], ["chat", "chat"]], headcount: [6, 9] })
  const counts: number[] = []
  watch(visitors, 600, () => counts.push(visitors.all.filter((walker) => busyWith(walker) !== AWAY).length))
  expect(Math.max(...counts)).toBe(9)
  expect(counts.filter((count) => count < 6).length / counts.length).toBeLessThan(0.08)
  expect(new Set(counts).size).toBeGreaterThan(3)
})

test("a room starts with any number of guests that it is to have", () => {
  const plan = { ...room, spots: Array.from({ length: 12 }, (_, i) => spot("chat", i, 1)) }
  const counts = Array.from({ length: 60 }, () => {
    const { all } = new Visitors(plan, { visits: [["chat"]], headcount: [4, 7] })
    return all.filter((walker) => busyWith(walker) !== AWAY).length
  })
  expect(new Set(counts)).toEqual(new Set([4, 5, 6, 7]))
})

test("whoever looks at two things goes from one place to another, and is out of sight once it has left", () => {
  const plan = { ...room, spots: [1, 2, 3].map((x) => spot("browse", x, 1)) }
  const visitors = opened([["browse", "browse"]], 1, plan)
  const guest = visitors.all[0]!
  const visits: number[][] = [[]]
  const isHidden = new Set<boolean | undefined>()
  watch(visitors, 200, () => {
    if (!guest.rest) return
    const visit = visits.at(-1)!
    if (busyWith(guest) === AWAY) {
      isHidden.add(currentStep(guest)!.stay!.hidden)
      if (visit.length > 0) visits.push([])
    } else if (visit.at(-1) !== guest.toX) visit.push(guest.toX)
  })
  expect(visits.length).toBeGreaterThan(3)
  for (const visit of visits.slice(0, -1)) expect(visit).toHaveLength(2)
  expect([...isHidden]).toEqual([true])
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
    pets: [],
  }
  const visitors = opened([["lookout", "sing"]], 1, plan)
  const guest = visitors.all[0]!
  const offTheStairs = new Set<number>()
  const at = { x: 0, y: 0, z: 0 }
  watch(visitors, 120, () => {
    visitors.locate(guest, at)
    if (at.x < 7.8) offTheStairs.add(at.y)
  })
  expect([...offTheStairs].toSorted()).toEqual([0, 2]) // only ever at the height of a floor
})

/** Two pets at home beside each other, and one place to do something with one. */
const petRoom = (activity: Activity, others: ReturnType<typeof spot>[] = []): RoomPlan => ({
  ...room,
  spots: [spot(activity, 1.5, 1), ...others],
  pets: [0, 1].map((i) => ({ x: 2 + i, y: 0, z: 2, heading: 0 })),
})

/** How far the two pets are from their homes. */
const strayed = ({ residents }: Visitors) => [...residents.values()].map(({ x, z }, i) => Math.hypot(x - 2 - i, z - 2))

test.each(["pet", "cuddle"] as const)(
  "to %s, a guest has the nearest pet come over, which goes home after that",
  (what) => {
    const visitors = new Visitors(petRoom(what), { visits: [[what]], headcount: [0, 1] })
    const guest = visitors.all[0]!
    const [near] = visitors.residents.values()
    /** How far from the guest the pet is while they are together, and from home while the guest has long been away. */
    const [together, apart]: [number[], number[]] = [[], []]
    const others: number[] = []
    const height = new Set<number>()
    watch(visitors, 150, () => {
      const { rest, pet, toX, toZ } = guest
      if (pet && rest && rest.time > 2) {
        together.push(Math.hypot(near!.x - toX, near!.z - toZ))
        height.add(Number(near!.y.toFixed(2)))
      }
      if (!pet && rest && rest.time > 5) apart.push(strayed(visitors)[0]!)
      others.push(strayed(visitors)[1]!)
    })
    expect(together.length).toBeGreaterThan(100)
    expect(Math.max(...together)).toBeLessThan(0.5)
    expect([...height]).toEqual([what === "cuddle" ? 0.08 : 0]) // in its lap, or on the floor
    expect(apart.length).toBeGreaterThan(20)
    expect(Math.max(...apart)).toBeLessThan(0.01)
    expect(Math.max(...others)).toBeLessThan(0.01)
  },
)

test("two guests never play with the same pet, nor any with one that races", () => {
  const plan = petRoom("pet", [spot("pet", 2, 1), spot("pet", 2.5, 1)])
  const racing = { x: 2, y: 0, z: 1.2, heading: 0, round: [] }
  const visitors = new Visitors({ ...plan, pets: [racing, ...plan.pets] }, { visits: [["pet"]], headcount: [3, 3] })
  const [racer] = visitors.residents.values()
  let most = 0
  watch(visitors, 200, () => {
    const pets = visitors.all.flatMap(({ pet }) => pet ?? [])
    expect(new Set(pets).size).toBe(pets.length)
    expect(pets).not.toContain(racer)
    most = Math.max(most, pets.length)
  })
  expect(most).toBe(2) // the third is left without one
})

test.each([
  [true, "walks with a pet"],
  [undefined, "walks alone"],
] as const)(
  "after the counter of a shop that sells pets (%s), a guest %s, and it comes back alone",
  (sellsPets, after) => {
    const plan = petRoom("order", [spot("staff", 3, 1)])
    const pets = plan.pets.map((home) => ({ ...home, isForSale: true as const }))
    const visitors = new Visitors({ ...plan, pets }, { visits: [["order"]], headcount: [0, 1], sellsPets })
    const guest = visitors.all.at(-1)!
    const seen: string[] = []
    watch(visitors, 120, () => {
      const entry = `${busyWith(guest) ?? "walks"} ${guest.pet ? "with a pet" : "alone"}`
      if (seen.at(-1) !== entry) seen.push(entry)
    })
    const comes = sellsPets ? ["order with a pet"] : []
    const all = ["walks alone", "order alone", ...comes, after, `${AWAY} alone`, "walks alone"]
    expect(seen.slice(0, all.length)).toEqual(all)
  },
)

/** Two chairs that face each other over a board, one more with its back to them, and a door beside the counter. */
const boardRoom = (what: Activity): RoomPlan => ({
  ...room,
  spots: [
    { ...spot(what, 1, 1), heading: Math.PI / 2 },
    { ...spot(what, 2, 1), heading: -Math.PI / 2 },
    { ...spot(what, 2.5, 1), heading: Math.PI / 2 },
    spot("order", -1, 0),
  ],
})

/** For how much longer a penguin is busy, in seconds. */
const left = ({ rest }: Walker) => rest!.seconds - rest!.time

test.each(["chat", "game", "duel"] as const)(
  "for a %s, two come together, begin at once, and leave right after each other",
  (what) => {
    const visitors = opened([[what], ["order", what]], 3, boardRoom(what))
    /** For each picture with both there, by how much their times left differ. */
    const together: number[] = []
    let [alone, pictures] = [0, 0]
    watch(visitors, 600, () => {
      const pair = visitors.all.filter((walker) => busyWith(walker) === what && walker.toX < 2.2)
      if (pair.length === 2) together.push(Math.abs(left(pair[0]!) - left(pair[1]!)))
      if (pair.length === 1) alone++
      pictures++
    })
    expect(together.length).toBeGreaterThan(alone)
    expect(Math.max(...together)).toBeLessThan(2.7)
    expect(together.length / pictures).toBeGreaterThan(0.3)
  },
)

test.each([
  ["chat", TURNS.chat],
  ["duel", TURNS.duel],
] as const)("in a %s, one is a turn ahead of the other, and whoever is alone stands still", (what, turn) => {
  const visitors = opened([[what], ["order", what]], 3, boardRoom(what))
  const [poses, ahead] = [new Set<string>(), new Set<string>()]
  watch(visitors, 300, () => {
    const pair = visitors.all.filter((walker) => busyWith(walker) === what && walker.toX < 2.2)
    poses.add(`${pair.length}: ${pair.map(({ rest }) => rest!.pose).join()}`)
    const [one, other] = pair.map((walker) => currentStep(walker)!.stay!.offset!)
    if (pair.length === 2) ahead.add(Math.abs(one! - other!).toFixed(3))
  })
  poses.delete("0: ")
  expect([...poses].toSorted()).toEqual(["1: stand", `2: ${what},${what}`])
  expect([...ahead]).toEqual([turn.toFixed(3)])
})

test("whoever is alone gets company, but not from somebody with food from the counter, and never from two at once", () => {
  const plan = boardRoom("game")
  plan.spots.push(...[1, 2, 3, 4].map((x) => spot("eat", x, 3)), spot("browse", 0, 2))
  // Only the first kind of guest comes to play, one at a time, so the others have to keep it company.
  const visitors = opened([["game"], ["order", "eat"], ["browse"]], 5, plan)
  const last = new Map<Walker, string>()
  const next = new Map<string, Set<string>>()
  let [alone, together] = [0, 0]
  watch(visitors, 1200, () => {
    for (const walker of visitors.all) {
      const what = walker.outing!.hangout.key.split(" ")[0]!
      const before = last.get(walker)
      if (before && before !== what) next.set(before, (next.get(before) ?? new Set()).add(what))
      last.set(walker, what)
    }
    const seated = visitors.all.filter((walker) => busyWith(walker) === "game" && walker.toX < 2.2).length
    if (seated === 1) alone++
    if (seated === 2) together++
  })
  expect(next.get("order")).toEqual(new Set(["eat"]))
  expect([...next.get("eat")!].filter((what) => what !== AWAY && what !== "game")).toEqual([])
  expect(next.get("browse")).toContain("game")
  expect(together).toBeGreaterThan(4 * alone)
})

test.each(["duel", "hoops", "change", "ride"] as const)(
  "somebody on a break comes in when another one is alone at something for two: %s",
  (what) => {
    const plan = boardRoom(what)
    plan.spots.splice(2, 1) // only two places
    const visitors = new Visitors(plan, { visits: [[what]], headcount: [0, 2] })
    let [meetings, wasTogether] = [0, false]
    watch(visitors, 600, () => {
      // Only a call ends the break of the second one.
      const guest = visitors.all.slice(1).find((walker) => busyWith(walker) === AWAY)
      if (guest && guest.rest!.time < 0.05) guest.rest!.seconds = Infinity
      const areTogether = visitors.all.every((walker) => walker.rest && busyWith(walker) === what)
      if (areTogether && !wasTogether) meetings++
      wasTogether = areTogether
    })
    expect(meetings).toBeGreaterThan(3)
  },
)

test("whoever finds no company at a board only sits there, and leaves in the end", () => {
  const visitors = opened([["game"]], 1, boardRoom("game"))
  const guest = visitors.all[0]!
  const poses = new Set<string | undefined>()
  let breaks = 0
  watch(visitors, 400, () => {
    if (busyWith(guest) === "game") poses.add(guest.rest!.pose)
    if (busyWith(guest) === AWAY && guest.rest!.time < 0.05) breaks++
  })
  expect([...poses]).toEqual(["sit"])
  expect(breaks).toBeGreaterThan(3)
})

test("all who dance or make music in a room keep the same time, whenever they came", () => {
  const plan = { ...room, spots: [spot("dance", 1, 1), spot("dance", 2, 1), spot("drum", 1, 3), spot("eat", 3, 3)] }
  const visitors = opened([["dance"], ["drum"], ["eat"]], 4, plan)
  const offsets = new Map<string, Set<number | undefined>>()
  watch(visitors, 200, () => {
    for (const walker of visitors.all) {
      const what = busyWith(walker)
      if (what) offsets.set(what, (offsets.get(what) ?? new Set()).add(currentStep(walker)!.stay!.offset))
    }
  })
  expect(offsets.get("dance")).toEqual(new Set([0]))
  expect(offsets.get("drum")).toEqual(new Set([0]))
  expect(offsets.get("eat")).toEqual(new Set([undefined]))
})
