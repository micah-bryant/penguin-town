import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { PENGUINS, REACH } from "../../src/life"
import { addVolleyball, type Bits } from "../../src/render/held"
import { SEA_LEVEL } from "../../src/sim/coast"
import { PLAY_SPOTS } from "../../src/sim/layout"
import { type Hangout, hangoutsAt } from "../../src/sim/outdoors"
import { PET_COLORS } from "../../src/sim/pets"
import { TOWN, wayTo } from "../../src/sim/town"
import { currentStep, TRACE, type Walker } from "../../src/sim/cast"
import { Walkers } from "../../src/sim/walkers"
import { trianglesOf } from "./glb"
import { seedChance } from "./luck"
import { atTheMiddle, doingAt, sizeOn } from "./walks"

// What penguins do on the snow, in the sea and at what stands about, done from beginning to end.

const FRAME = 1 / 30
const everything = hangoutsAt([...TOWN, ...PLAY_SPOTS], wayTo)

beforeEach(() => void vi.spyOn(Math, "random").mockReturnValue(0.9)) // no pet, and not out yet
afterEach(() => void vi.restoreAllMocks())

const place = ({ fromX, fromY, fromZ, toX, toY, toZ, progress }: Walker) => ({
  x: fromX + (toX - fromX) * progress,
  y: fromY + (toY - fromY) * progress,
  z: fromZ + (toZ - fromZ) * progress,
})

/** Sends a penguin off to do something, from the tile it is entered from. */
function send(walker: Walker, hangout: Hangout) {
  const { x, z } = hangout.door!
  const at = { fromX: x, toX: x, fromY: 0, toY: 0, fromZ: z, toZ: z, rest: undefined, progress: 1 }
  Object.assign(walker, at, { outing: { hangout, step: -1 } })
}

/**
 * Lets a penguin do something from beginning to end, and calls `look` after each frame. `reach` is how far there is open
 * snow around.
 */
function visit(hangout: Hangout, look: (walker: Walker, walkers: Walkers) => void, reach = 40): Walkers {
  const walkers = new Walkers(reach, (x, z) => Number(Math.max(Math.abs(x), Math.abs(z)) <= reach))
  walkers.settle(1, [hangout])
  const [walker] = walkers.all as [Walker]
  send(walker, hangout)
  let seconds = 0
  while (walker.outing) {
    walkers.advance(FRAME)
    look(walker, walkers)
    if ((seconds += FRAME) > 400) throw new Error(`${hangout.key} never ends`)
  }
  return walkers
}

test("whatever penguins do out there comes to an end, back where they came in, without leaps", () => {
  for (const hangout of everything.filter(({ door }) => door)) {
    let last: ReturnType<typeof place> | undefined
    let fastest = 0
    const { all } = visit(hangout, (walker) => {
      const now = place(walker)
      if (last) fastest = Math.max(fastest, Math.hypot(now.x - last.x, now.y - last.y, now.z - last.z) / FRAME)
      last = now
    })
    expect(fastest, hangout.key).toBeLessThan(5)
    expect({ x: all[0]!.toX, z: all[0]!.toZ }, hangout.key).toEqual(hangout.door)
  }
})

test("nobody starts out hidden, under the snow or in the middle of a leap, as they stay so with less motion", () => {
  seedChance()
  const seen = new Set<string>()
  for (let round = 0; round < 20; round++) {
    const walkers = new Walkers(REACH, (x, z) => (x === 0 ? 1 : Number(Math.abs(z) < 10)))
    walkers.settle(PENGUINS, everything)
    for (const walker of walkers.all.filter(({ outing }) => outing)) {
      const { stay, y } = currentStep(walker)!
      seen.add(walker.outing!.hangout.key)
      expect(stay!.hidden, walker.outing!.hangout.key).toBeUndefined()
      expect(y, walker.outing!.hangout.key).toBeGreaterThan(SEA_LEVEL)
    }
  }
  expect(seen.size).toBeGreaterThan(90)
})

test("swimmers go down into the sea, leap out of it twice, and come back dry", () => {
  const [swim] = doingAt({ type: "swim", x: 0, z: 0, turn: 0 }) as [Hangout]
  const heights: number[] = []
  const poses = new Set<string>()
  visit(swim, (walker) => {
    if (currentStep(walker)?.gait === "swim" && place(walker).z > 1) heights.push(place(walker).y)
    if (walker.rest) poses.add(walker.rest.pose)
  })
  const isOut = heights.map((y) => y > SEA_LEVEL + 0.2)
  expect(isOut.filter((out, i) => out && !isOut[i - 1])).toHaveLength(2)
  expect(heights.filter((y) => Math.abs(y - SEA_LEVEL) < 0.02).length / heights.length).toBeGreaterThan(0.5)
  expect(poses).toContain("shiver")
})

test("on its belly, a penguin gathers speed down the snow slide and glides to a stop on the flat", () => {
  const [slide] = doingAt(atTheMiddle("snowSlide")) as [Hangout]
  const run = slide.steps
    .slice(
      0,
      slide.steps.findIndex(({ stay }, i) => i > 12 && stay),
    )
    .filter((s) => s.gait === "belly")
  const speeds = run.map(({ speed }) => speed!)
  const fastest = speeds.indexOf(Math.max(...speeds))
  expect(run[0]!.y).toBeGreaterThan(0.6)
  expect(speeds[0]).toBeLessThan(1)
  expect(speeds.at(-1)).toBeLessThan(1)
  for (let i = 1; i < speeds.length; i++) expect(Math.sign(speeds[i]! - speeds[i - 1]!)).not.toBe(i <= fastest ? -1 : 1)
  const last = run.at(-1)!
  expect([last.y, last.normal?.y]).toEqual([0, 1])
  expect(last.z).toBeGreaterThan(2) // well beyond the foot of the slide
  // Head first down the slope: square to it, so leaning forward.
  expect(run[3]!.normal!.z).toBeGreaterThan(0.3)
})

test("a snow angel stays in the snow for a while, and nobody lies down on it until it is gone", () => {
  const [angel] = doingAt({ type: "snowAngel", x: 0, z: 0, turn: 0 }) as [Hangout]
  let whileLying = 0
  const walkers = visit(
    angel,
    (walker, { traces }) => {
      if (walker.rest?.pose === "angel") whileLying = Math.max(whileLying, traces.get(angel.key)!.stage)
    },
    4,
  )
  expect(whileLying).toBe(1)
  expect(walkers.traces.get(angel.key)).toMatchObject({ kind: "angel", stage: 1 })
  vi.mocked(Math.random).mockReturnValue(0.01) // from now on, it sets off for whatever there is to do
  const [walker] = walkers.all as [Walker]
  for (let t = 0; t < TRACE.lasts - 5; t += 0.5) {
    walkers.advance(0.5)
    expect(walker.outing).toBeUndefined()
  }
  expect(walkers.traces.size).toBe(1)
  for (let t = 0; t < 10; t += 0.5) walkers.advance(0.5)
  expect(walkers.traces.size).toBe(0)
  expect(walker.outing).toBeDefined()
})

test("a snowball grows as it is rolled, and three of them, each smaller, become a snowman with a face", () => {
  const [making] = doingAt({ type: "snowball", x: 0, z: 0, turn: 0 }) as [Hangout]
  const stages: number[] = []
  visit(making, (_, { traces }) => {
    const { stage } = traces.get(making.key) ?? {}
    if (stage !== undefined && stage !== stages.at(-1)) stages.push(stage)
  })
  expect(stages).toEqual([0, 1, 2, 3, 4])
  const rolls: number[][] = []
  for (const [i, { ball, gait }] of making.steps.entries()) {
    if (gait !== "push") continue
    if (making.steps[i - 1]!.gait !== "push") rolls.push([])
    rolls.at(-1)!.push(ball!)
  }
  expect(rolls).toHaveLength(3)
  for (const roll of rolls) expect(roll).toEqual(roll.toSorted((a, b) => a - b))
  const across = rolls.map((roll) => roll.at(-1)!)
  expect(across).toEqual(across.toSorted((a, b) => b - a))
  // Each is rolled as far as the snowman, so that it is where the next picture shows it.
  const built = making.trace!.place
  const pushed = making.steps.find(({ gait }, i) => gait === "push" && making.steps[i + 1]!.gait !== "push")!
  expect(Math.hypot(pushed.x - built.x, pushed.z - built.z) - 0.13 - across[0]! / 2).toBeCloseTo(0, 1)
})

test.each(["cafeTable", "pizzaTable"] as const)("at the %s, two sit on its chairs, turned to each other", (type) => {
  const seats = doingAt(atTheMiddle(type)).map(({ steps }) => steps.find(({ stay }) => stay)!)
  expect(seats).toHaveLength(2)
  const surface = trianglesOf(type).flat()
  for (const { x, y, z, stay } of seats) {
    const seat = surface.filter(([px, , pz]) => Math.hypot(px - x, pz - z) < 0.2).map(([, up]) => up)
    expect(seat.some((up) => Math.abs(up - y) < 0.01)).toBe(true)
    expect(Math.sin(stay!.heading) * Math.sign(x)).toBeLessThan(-0.8)
  }
})

/** How high a triangle is over a point of the ground, if it is over that at all. */
function heightOver([a, b, c]: number[][], x: number, z: number): number | undefined {
  const side = ([fromX, , fromZ]: number[], [toX, , toZ]: number[]) =>
    (toX! - fromX!) * (z - fromZ!) - (toZ! - fromZ!) * (x - fromX!)
  const shares = [side(b!, c!), side(c!, a!), side(a!, b!)]
  const whole = shares[0]! + shares[1]! + shares[2]!
  if (Math.abs(whole) < 1e-9 || shares.some((share) => share / whole < 0)) return undefined
  return (shares[0]! * a![1]! + shares[1]! * b![1]! + shares[2]! * c![1]!) / whole
}

test("in the log cabin, one sits on the cushion of the wing chair, facing the fire", () => {
  const seat = doingAt(atTheMiddle("logCabin"))[0]!.steps.find(({ stay }) => stay)!
  const under = trianglesOf("logCabin").flatMap((triangle) => heightOver(triangle, seat.x, seat.z) ?? [])
  expect(Math.max(...under.filter((height) => height < seat.y + 0.2))).toBeCloseTo(seat.y, 1.5)
  expect(Math.sin(seat.stay!.heading)).toBeGreaterThan(0.4)
})

test("a crowd has places for ten friends, each with room of its own, who dance in time with each other", () => {
  const friends = doingAt({ type: "crowd", x: 0, z: 0, turn: 0 })
  expect(friends).toHaveLength(10)
  const places = friends.map(({ steps }) => steps.filter(({ stay }) => stay))
  for (const [i, stays] of places.entries()) {
    expect(new Set(stays.map(({ stay }) => stay!.pose))).toEqual(new Set(["talk", "dance", "wave", "stand"]))
    const dances = stays.filter(({ stay }) => stay!.pose === "dance")
    expect(dances.map(({ stay }) => stay!.offset)).toEqual(dances.map(() => 0))
    for (const [other] of places.slice(i + 1))
      expect(Math.hypot(stays[0]!.x - other!.x, stays[0]!.z - other!.z)).toBeGreaterThan(0.55)
  }
})

/** Where the net is, from the first player. */
const HALFWAY = 0.62 * sizeOn("volleyball")

/** Where the ball of a volleyball rally is drawn: how far from the first player toward the other, and how high. */
function ballsOf(walkers: Walkers, players: Hangout[]) {
  const balls: { along: number; up: number }[] = []
  const [first] = players
  for (const walker of walkers.all.filter(({ rest }) => rest?.pose === "volley")) {
    const { stay } = currentStep(walker)!
    const other = walkers.all.find(
      ({ outing, rest }) => outing?.hangout.key === stay!.partner && rest?.pose === "volley",
    )
    const distance = 1.24 * sizeOn("volleyball")
    const isFirst = walker.outing!.hangout.key === first!.key
    const bits = {
      from: () => bits,
      add: (_: string, __: number, ___: number, up: number, ahead: number) =>
        balls.push({ along: isFirst ? ahead : distance - ahead, up }),
    }
    const at = { x: 0, y: 0, z: 0, heading: 0 }
    addVolleyball(
      bits as unknown as Bits,
      at,
      walker.rest!.time,
      walkers.clock - stay!.offset!,
      other && { distance, there: other.rest!.time },
    )
  }
  return balls
}

test("a volleyball goes to and fro over the net, or up and down over a player that is alone, and never leaps", () => {
  const players = doingAt(atTheMiddle("volleyball"))
  const walkers = new Walkers(6, () => 1)
  walkers.settle(2)
  let last: { along: number; up: number } | undefined
  const crossed = { over: 0, back: 0 }
  let alone = 0
  let fastest = 0
  let lowest = Infinity
  const [one, two] = walkers.all as [Walker, Walker]
  for (let t = 0; t < 400; t += FRAME) {
    // The second one comes and goes, while the first keeps coming back.
    if (!one.outing) send(one, players[0]!)
    if (!two.outing && t % 90 > 45) send(two, players[1]!)
    walkers.advance(FRAME)
    const balls = ballsOf(walkers, players)
    expect(balls.length).toBeLessThanOrEqual(1)
    const [ball] = balls
    if (ball && last) {
      fastest = Math.max(fastest, Math.hypot(ball.along - last.along, ball.up - last.up) / FRAME)
      if (last.along < HALFWAY && ball.along >= HALFWAY) crossed.over++
      if (last.along > HALFWAY && ball.along <= HALFWAY) crossed.back++
      if (Math.abs(ball.along - HALFWAY) < 0.05) lowest = Math.min(lowest, ball.up)
    }
    if (ball && walkers.all.filter(({ rest }) => rest?.pose === "volley").length === 1) alone++
    last = ball
  }
  expect(crossed.over).toBeGreaterThan(10)
  expect(crossed.back).toBeGreaterThan(10)
  expect(fastest).toBeLessThan(9)
  expect(lowest).toBeGreaterThan(0.8 * sizeOn("volleyball") + 0.1) // the net is 0.8 of its size high
  expect(alone * FRAME).toBeGreaterThan(20)
})

test("a volleyball is up in the air from the start, before the first time that its player hits it", () => {
  const heights: number[] = []
  const bits = { from: () => bits, add: (...[, , , up]: number[]) => heights.push(up!) } as unknown as Bits
  const at = { x: 0, y: 0, z: 0, heading: 0 }
  for (let time = -1.3; time < 0; time += 0.1) addVolleyball(bits, at, 60, time, { distance: 1.24, there: 60 })
  expect(heights.length).toBeGreaterThan(0)
  expect(Math.min(...heights)).toBeGreaterThan(0.4)
})

test("the wave goes through the stands from seat to seat", () => {
  const offsets = doingAt(atTheMiddle("bleachers")).map(
    ({ steps }) => steps.find(({ stay }) => stay?.pose === "cheer")!.stay!.offset!,
  )
  expect(new Set(offsets).size).toBe(offsets.length)
  for (const offset of offsets) expect(offset).toBeLessThan(2)
})

test("pets come in many colors, and each keeps its own", () => {
  const walkers = new Walkers(REACH, () => 1)
  walkers.settle(0, everything)
  const colors = [...walkers.residents.values()].map(({ color }) => color)
  expect(new Set(colors).size).toBe(6)
  vi.mocked(Math.random).mockReturnValue(0.015) // everyone has a pet
  const own = new Walkers(5, () => 1)
  own.settle(3)
  for (const { pet } of own.all) expect(pet!.color).toBeLessThan(PET_COLORS)
  for (let i = 0; i < 100; i++) walkers.advance(0.1)
  expect([...walkers.residents.values()].map(({ color }) => color)).toEqual(colors)
})
