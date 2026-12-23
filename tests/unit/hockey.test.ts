import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { REACH } from "../../src/life"
import { BLADE, GOAL } from "../../src/sim/hockey"
import { hangoutsAt } from "../../src/sim/outdoors"
import { seenFrom } from "../../src/sim/shapes"
import { TOWN, wayTo } from "../../src/sim/town"
import { currentStep, type Walker } from "../../src/sim/cast"
import { Walkers } from "../../src/sim/walkers"
import { seedChance } from "./luck"
import { drawn, startLife } from "./stage"
import { alongTheWay, anyNumber, atTheMiddle, sizeOn, standingPoints, straightFrom } from "./walks"

// The hockey match at the Ice Rink.

vi.mock("../../src/render/snowfall", () => ({ createSnowfall: () => ({ snow: new THREE.Group(), fall: () => {} }) }))
beforeEach(seedChance)
afterEach(() => {
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

const FRAME = 1 / 30
const RINK = TOWN.find(({ type }) => type === "iceRink")!
const hangouts = hangoutsAt([RINK], wayTo).map(anyNumber)
const isHockey = ({ steps }: (typeof hangouts)[number]) => steps.some(({ stay }) => stay?.shoots)
const PLACES = hangouts.filter(isHockey)

const SIZE = sizeOn("iceRink")

const isPlaying = (walker: Walker) => walker.rest !== undefined && currentStep(walker)?.stay?.shoots !== undefined
const sideOf = (walker: Walker) => currentStep(walker)!.stay!.shoots!

/** Starts with some of the players on the ice, while everyone else that there may be strolls far away. */
function start(count: number, among = PLACES) {
  const walkers = new Walkers(REACH, (x, z) => Number(Math.abs(x) + Math.abs(z) < REACH))
  vi.spyOn(Math, "random").mockReturnValue(0.3) // each starts out there, at the start of its time
  walkers.settle(count, among, 0, RINK)
  seedChance()
  expect(walkers.all.filter(isPlaying)).toHaveLength(count)
  return walkers
}

/** Goes on for some seconds, with something to look at after each frame. */
function watch(walkers: Walkers, seconds: number, look: () => void) {
  for (let time = 0; time < seconds; time += FRAME) {
    walkers.advance(FRAME)
    look()
  }
}

/** Where the puck is, seen from the middle of the rink: to its right and to its front. */
const puckOf = ({ puck }: Walkers) => puck && seenFrom(RINK, [puck.x, puck.z])

/** Whether a point is at the end of a player's stick. */
const isAtStick = ({ x, z }: { x: number; z: number }, { toX, toZ, heading }: Walker) => {
  const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
  const [bladeX, bladeZ] = [toX + sin * BLADE.ahead + cos * BLADE.side, toZ + cos * BLADE.ahead - sin * BLADE.side]
  return Math.hypot(bladeX - x, bladeZ - z) < 0.08
}

/** Where a penguin is, on its way too. */
const placeOf = ({ fromX, fromZ, toX, toZ, progress }: Walker) => [
  fromX + (toX - fromX) * progress,
  fromZ + (toZ - fromZ) * progress,
]

test("three can play for each goal", () => {
  const sides = PLACES.map(({ steps }) => steps.find(({ stay }) => stay?.shoots)!.stay!.shoots)
  expect(sides.toSorted()).toEqual([-1, -1, -1, 1, 1, 1])
})

/** How often things happen on the ice in some seconds, and how fast the puck goes at most. */
function played(walkers: Walkers, seconds: number) {
  const seen = {
    goals: 0,
    shots: 0,
    passes: 0,
    fastest: 0,
    widest: 0,
    cheering: [] as Walker[][],
    scorers: [] as Walker[][],
  }
  let last: ReturnType<typeof puckOf>
  let wasIn = false
  watch(walkers, seconds, () => {
    const puck = puckOf(walkers)!
    const speed = last ? Math.hypot(puck[0] - last[0], puck[1] - last[1]) / FRAME : 0
    seen.fastest = Math.max(seen.fastest, speed)
    last = puck
    const isIn = Math.abs(puck[0]) > GOAL.line
    if (isIn) seen.widest = Math.max(seen.widest, Math.abs(puck[1]))
    if (isIn && !wasIn) {
      seen.goals++
      seen.cheering.push(walkers.all.filter(({ rest }) => rest?.pose === "celebrate"))
      seen.scorers.push(walkers.all.filter((walker) => isPlaying(walker) && sideOf(walker) === Math.sign(puck[0])))
    }
    wasIn = isIn
    // The puck is on its way right after it was hit.
    const hits = walkers.all.filter(
      ({ rest }) => rest?.pose === "shoot" && rest.time > 0.05 && rest.time <= 0.05 + FRAME,
    )
    seen[speed > 4 ? "shots" : "passes"] += hits.length
  })
  return seen
}

test.each([1, 2, 3, 6])(
  "%i on the ice shoot and score, those whose goal it is cheer, and the puck never leaps",
  (count) => {
    const { goals, shots, fastest, widest, cheering, scorers } = played(start(count), 45)
    expect(goals).toBeGreaterThanOrEqual(2)
    expect(shots).toBeGreaterThanOrEqual(goals)
    expect(cheering).toEqual(scorers)
    expect(widest).toBeLessThan(GOAL.half) // between the posts
    expect(fastest).toBeLessThan(6.5)
  },
)

test("players with mates on the ice pass to them", () => expect(played(start(6), 45).passes).toBeGreaterThan(1))

test("players skate smoothly, clear of the boards, the goals and each other", () => {
  // Only what a player could bump into, and points in the same place only once: this looks at it many times.
  const inReach = standingPoints("iceRink").filter(([, up]) => up > 0.1 && up < 0.55)
  const model = [...new Map(inReach.map((point) => [point.map((each) => each.toFixed(2)).join(), point])).values()]
  const walkers = start(6)
  const before = new Map<Walker, { x: number; z: number; heading: number }>()
  const inTheWay = new Set<string>()
  const checked = new Map<Walker, { x: number; y: number; z: number }>()
  let [fastest, sharpest, nearest, frames] = [0, 0, Infinity, 0]
  watch(walkers, 55, () => {
    const isLooking = frames++ % 5 === 0
    const players = walkers.all.filter(isPlaying)
    for (const seen of [before, checked]) for (const walker of seen.keys()) if (!isPlaying(walker)) seen.delete(walker) // it may come back elsewhere
    for (const [i, walker] of players.entries()) {
      const { fromX, fromZ, toX, toZ, toY, heading } = walker
      expect([fromX, fromZ]).toEqual([toX, toZ])
      const last = before.get(walker)
      if (last) {
        fastest = Math.max(fastest, Math.hypot(toX - last.x, toZ - last.z) / FRAME)
        const turn = heading - last.heading
        sharpest = Math.max(sharpest, Math.abs(Math.atan2(Math.sin(turn), Math.cos(turn))) / FRAME)
      }
      before.set(walker, { x: toX, z: toZ, heading })
      for (const other of players.slice(i + 1))
        nearest = Math.min(nearest, Math.hypot(other.toX - toX, other.toZ - toZ))
      const [x, z] = seenFrom(RINK, [toX, toZ])
      const at = { x, y: toY, z }
      if (!isLooking) continue
      for (const point of alongTheWay(model, checked.get(walker) ?? at, at, 0.05))
        inTheWay.add(point.map((each) => each.toFixed(1)).join())
      checked.set(walker, at)
    }
  })
  expect(fastest).toBeLessThan(3.2)
  expect(sharpest).toBeLessThan(8)
  expect(nearest).toBeGreaterThan(0.25)
  expect([...inTheWay]).toEqual([])
})

test("whoever has the puck has it at the end of its stick, and the match goes to both ends", () => {
  const walkers = start(6)
  let [atAStick, frames] = [0, 0]
  const ends = new Set<number>()
  watch(walkers, 50, () => {
    const { x, z } = walkers.puck!
    frames++
    const isAt = ({ toX, toZ, heading }: Walker) => {
      const [sin, cos] = [Math.sin(heading), Math.cos(heading)]
      const [bladeX, bladeZ] = [toX + sin * BLADE.ahead + cos * BLADE.side, toZ + cos * BLADE.ahead - sin * BLADE.side]
      return Math.hypot(bladeX - x, bladeZ - z) < 0.08
    }
    if (walkers.all.some(isAt)) atAStick++
    const [right] = puckOf(walkers)!
    if (Math.abs(right) > 1.2 * SIZE) ends.add(Math.sign(right))
  })
  expect(atAStick / frames).toBeGreaterThan(0.35)
  expect(ends).toEqual(new Set([1, -1]))
})

test("players come and go, and the last to leave takes the puck along", () => {
  const walkers = start(6)
  let last = walkers.all.map(placeOf)
  let [fastest, fewest, longest, empty] = [0, 6, 0, 0]
  const since = new Map<Walker, number>()
  const counts = new Set<number>()
  watch(walkers, 1500, () => {
    const now = walkers.all.map(placeOf)
    for (const [i, [x, z]] of now.entries())
      fastest = Math.max(fastest, Math.hypot(x! - last[i]![0]!, z! - last[i]![1]!) / FRAME)
    last = now
    const players = walkers.all.filter(isPlaying)
    counts.add(players.length)
    fewest = Math.min(fewest, players.length)
    if (players.length === 0) empty++
    // The puck is there as soon as the first one has come, and no longer than the last one.
    const veterans = players.filter(({ rest }) => rest!.seconds === Infinity)
    expect(walkers.puck !== undefined).toBe(veterans.length > 0)
    for (const walker of walkers.all) {
      const playing = isPlaying(walker) ? (since.get(walker) ?? 0) + FRAME : 0
      since.set(walker, playing)
      longest = Math.max(longest, playing)
    }
  })
  expect(fastest).toBeLessThan(3.2)
  expect(fewest).toBe(0)
  expect(empty).toBeGreaterThan(0)
  expect(counts.size).toBeGreaterThan(3)
  expect(longest).toBeLessThan(150)
})

test("the match is played on a rink that is turned as well", () => {
  const rink = { ...atTheMiddle("iceRink"), x: 3, z: -4, turn: 130 }
  const walkers = new Walkers(REACH, () => 1)
  vi.spyOn(Math, "random").mockReturnValue(0.3)
  const places = hangoutsAt(
    [rink],
    straightFrom(() => true),
  )
  walkers.settle(4, places.filter(isHockey), 0, rink)
  seedChance()
  let furthest = 0
  let atAStick = 0
  watch(walkers, 40, () => {
    if (walkers.all.some((walker) => isAtStick(walkers.puck!, walker))) atAStick++
    for (const { x, z } of [
      walkers.puck!,
      ...walkers.all.filter(isPlaying).map(({ toX, toZ }) => ({ x: toX, z: toZ })),
    ]) {
      const [right, front] = seenFrom(rink, [x, z])
      expect(Math.abs(front)).toBeLessThan(1.8 * SIZE)
      furthest = Math.max(furthest, Math.abs(right))
    }
  })
  expect(furthest).toBeLessThan(2.3 * SIZE)
  expect((atAStick * FRAME) / 40).toBeGreaterThan(0.35)
})

test("the puck and the sticks are drawn, on a still picture too", () => {
  for (const isStill of [false, true]) {
    const { bits, advance } = startLife(undefined, isStill)
    const onIce = () =>
      bits.flatMap(drawn).filter(({ x, z }) => {
        const [right, front] = seenFrom(RINK, [x, z])
        return Math.abs(right) < 2.4 * SIZE && Math.abs(front) < 1.8 * SIZE
      })
    advance(0.1)
    expect(onIce().filter(({ y }) => y < 0.1).length).toBeGreaterThanOrEqual(1)
    // At least four are at the rink from the start, one of whom may only watch. Each stick is of three pieces.
    expect(onIce().length).toBeGreaterThanOrEqual(1 + 3 * 3)
  }
})

test("whoever leaves the ice last has the puck at its stick", () => {
  for (const place of PLACES) {
    const walkers = start(1, [place])
    const [player] = walkers.all.filter(isPlaying) as [Walker]
    let puck = walkers.puck!
    for (let time = 0; walkers.puck && time < 200; time += FRAME) {
      puck = walkers.puck
      walkers.advance(FRAME)
    }
    expect(walkers.puck).toBeUndefined()
    const [x, z] = placeOf(player) as [number, number]
    expect(Math.hypot(puck.x - x, puck.z - z)).toBeLessThan(0.7)
  }
})
