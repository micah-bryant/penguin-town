import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { loadModels, loadPenguin, loadRoom } from "../../src/render/assets"
import { CrowdLayer } from "../../src/render/crowd"
import { Bits } from "../../src/render/held"
import { addRoomParts } from "../../src/render/roomParts"
import { firedFor } from "../../src/sim/boilerRoom"
import { currentStep, type Walker } from "../../src/sim/cast"
import { RUMMAGE, STOKING } from "../../src/sim/pose"
import { ROOMS } from "../../src/sim/rooms"
import { AWAY, Visitors } from "../../src/sim/visitors"
import { edgePointsOf, loadFromDisk, surfaceOf, trianglesOf } from "./glb"
import { seedChance } from "./luck"
import { drawn } from "./stage"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false })) // which reads the page's address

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

const isAway = ({ rest, outing }: Walker) => rest !== undefined && outing!.hangout.key === AWAY

/** The Boiler Room, who is busy there, and what is drawn of the room itself in one color. */
async function boilerRoom(rules = ROOMS.boilerRoom) {
  const { plan } = await loadRoom("boilerRoom")
  const visitors = new Visitors(plan, rules)
  const busy = (what: string) => visitors.all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith(what))
  const bits = new Bits(300)
  const color = new THREE.Color()
  const inColor = ({ meshes }: Bits, hex: number) =>
    meshes.flatMap((mesh) =>
      drawn(mesh).filter((_, i) => {
        mesh.getColorAt(i, color)
        return color.getHex() === hex
      }),
    )
  const parts = (hex: number) => {
    bits.clear()
    addRoomParts(bits, "boilerRoom", visitors.clock, visitors)
    return inColor(bits, hex)
  }
  const pets = await loadModels(["pet", "petGrumpy", "petToothy"])
  const crowd = new CrowdLayer(await loadPenguin(), pets, { penguins: 40, pets: 1, bits: 300 })
  /** What the guests hold, in one color. */
  const held = (hex: number) => {
    crowd.clear()
    crowd.draw(visitors, 0)
    return inColor(crowd.bits, hex)
  }
  return { plan, visitors, busy, parts, held }
}

test("in the Boiler Room, the needle climbs with each load of coal until a friend waves and turns the valve, and steam comes out", async () => {
  const { visitors, busy, parts } = await boilerRoom()
  const middle = -2.68 * 1.55
  /** Where the needle points and how many white puffs there are, in each second of a round, and what both do then. */
  const needle = new Map<number, number>()
  const steam = new Map<number, number>()
  const doing = new Set<string>()
  watch(visitors, 1200, () => {
    const t = firedFor(visitors.all, visitors.clock)
    if (t === undefined || t < 0 || t >= 2 * STOKING.round) return
    const second = Math.floor(t % STOKING.round)
    needle.set(second, parts(0xc8202a)[0]!.x - middle)
    steam.set(second, parts(0xffffff).length)
    doing.add(`${second} ${busy("stoke")!.rest!.pose} ${busy("gauge")!.rest!.pose}`)
  })
  const [cold, warm, hot, after] = [0, 5, 13, 22].map((second) => needle.get(second)!)
  expect(warm!).toBeGreaterThan(cold! + 0.01)
  expect(hot!).toBeGreaterThan(warm! + 0.01)
  expect(after!).toBeCloseTo(cold!, 1)
  expect(steam.get(17)! - steam.get(5)!).toBeGreaterThan(8)
  for (const each of ["5 stoke stand", "13 stand wave", "17 stand decorate", "21 applaud stand"])
    expect(doing).toContain(each)
})

test("in the Boiler Room, each load of coal flies into the fire, which flares up and smokes, and the valve turns once it is too hot", async () => {
  const { visitors, parts } = await boilerRoom()
  /** How high up the coal is, and how many flames and clouds of smoke there are, at some moments of a load. */
  const coal = new Map<number, number | undefined>()
  const [flames, smoke] = [new Map<number, number>(), new Map<number, number>()]
  const valve = new Map<number, THREE.Vector3>()
  watch(visitors, 900, () => {
    const t = firedFor(visitors.all, visitors.clock)
    if (t === undefined || t < 0 || t >= 2 * STOKING.round) return
    const now = t % STOKING.round
    valve.set(Math.floor(now), parts(0x9cc7a3)[0]!)
    if (now > STOKING.waves) return void flames.set(-1, (flames.get(-1) ?? 0) + parts(0xff8420).length)
    const moment = Math.round((now % STOKING.load) * 10)
    coal.set(moment, parts(0x23252e)[0]?.y)
    flames.set(moment, parts(0xff8420).length)
    smoke.set(moment, parts(0x9a9ea8).length)
  })
  expect(coal.get(2)).toBeUndefined()
  expect(coal.get(10)!).toBeLessThan(0.45)
  expect(coal.get(17)!).toBeGreaterThan(0.6)
  expect(coal.get(20)).toBeUndefined()
  expect([flames.get(10), flames.get(23), flames.get(-1)]).toEqual([0, 3, 0])
  expect(smoke.get(10)).toBe(0)
  expect(smoke.get(24)).toBeGreaterThan(3)
  expect(valve.get(13)!.distanceTo(valve.get(5)!)).toBe(0)
  expect(valve.get(16)!.distanceTo(valve.get(5)!)).toBeGreaterThan(0.1)
})

test("in the Boiler Room, drops fall into the puddle, which gets smaller while somebody mops", async () => {
  const { visitors, busy, parts } = await boilerRoom()
  const [water, shine] = [0xc3dbf0, 0xf2f8fd]
  const splashes = parts(water).filter(({ y }) => y < 0.03).length
  /** How far it reaches while nobody mops, and halfway through that. */
  const size = new Map<boolean, number>()
  let farthest = 0
  let drops = 0
  watch(visitors, 300, () => {
    const puddle = parts(water).filter(({ y }) => y < 0.03)
    const across = Math.max(...puddle.map(({ x }) => x)) - Math.min(...puddle.map(({ x }) => x))
    const time = busy("mop")?.rest!.time
    if (time === undefined || (time > 5 && time < 6.5)) size.set(time !== undefined, across)
    const ring = parts(shine).find((_, i, all) => i === splashes && all.length > splashes)
    if (!ring) return
    drops++
    farthest = Math.max(farthest, Math.min(...puddle.map(({ x, z }) => Math.hypot(x - ring.x, z - ring.z))))
  })
  expect(drops).toBeGreaterThan(100)
  expect(farthest).toBeLessThan(0.1) // while somebody mops, too
  expect(size.get(true)!).toBeLessThan(size.get(false)! * 0.7)
})

test("in the Boiler Room, a drawer is open whenever somebody takes a paper out of it, which nobody has before", async () => {
  const { visitors, held, parts } = await boilerRoom()
  /** The black of the name on a folded paper. */
  const papers = () => held(0x2b2b2f)
  const takes = new Set<object>()
  watch(visitors, 600, () => {
    const all = papers()
    for (const { rest, outing, toX, toZ } of visitors.all) {
      if (!rest || !outing!.hangout.key.startsWith("rummage")) continue
      const near = all.filter(({ x, z }) => Math.abs(x - toX) < 0.3 && z < toZ && z > toZ - 1.2)
      expect(near).toHaveLength(rest.time < RUMMAGE.finds ? 0 : 1)
      if (rest.time < RUMMAGE.finds || rest.time > RUMMAGE.out) continue
      takes.add(rest)
      const handle = parts(0xc9cedb).find(({ x }) => Math.abs(x - toX) < 0.4)!
      expect(handle.z).toBeGreaterThan((-1.65 + 0.15) * 1.55)
    }
  })
  expect(takes.size).toBeGreaterThan(15)
})

test.each([
  ["whoever comes or goes", ROOMS.boilerRoom, ["stand together", "stoke together", "applaud together", "mop"]],
  ["with one alone at the coal", { visits: [["stoke"]], headcount: [0, 1] }, ["stand alone", "stoke alone"]],
  ["when a friend comes at any moment", { visits: [["stoke"], ["gauge"]], headcount: [0, 2] }, ["stoke together"]],
] satisfies [string, typeof ROOMS.boilerRoom, string[]][])(
  "in the Boiler Room, the shovel, the mop and the drawers never jump, %s",
  async (_, rules, does) => {
    const { visitors, busy, parts } = await boilerRoom(rules)
    /** The two handles, and those on the two drawers. */
    const seen = () => [...parts(0x8a5a34), ...parts(0xc9cedb)]
    let last = seen()
    const furthest = last.map(() => 0)
    const did = new Set<string>()
    for (let time = 0; time < 600; time += 1 / 30) {
      visitors.advance(1 / 30)
      const now = seen()
      expect(now).toHaveLength(last.length)
      for (const [i, at] of now.entries()) furthest[i] = Math.max(furthest[i]!, at.distanceTo(last[i]!))
      last = now
      const [stoker, minder] = [busy("stoke"), busy("gauge")]
      if (stoker) did.add(`${stoker.rest!.pose} ${minder ? "together" : "alone"}`)
      if (busy("mop")) did.add("mop")
    }
    expect(Math.max(...furthest)).toBeLessThan(0.2)
    // Each of them is used, if there is somebody for that.
    expect(furthest.filter((far) => far > 0.01)).toHaveLength(does.includes("mop") ? 4 : 1)
    expect([...did]).toEqual(expect.arrayContaining(does))
  },
)

test("in the Boiler Room, whoever takes an old paper out of a drawer has it all the way to where it is read, and out of the door", async () => {
  const { plan, visitors } = await boilerRoom()
  const holds = new Set<Walker>()
  const [read, dropped] = [new Set<object>(), new Set<string>()]
  watch(visitors, 1200, () => {
    for (const walker of visitors.all) {
      const { rest, outing } = walker
      if (currentStep(walker)?.gear === "newspaper") holds.add(walker)
      else if (holds.delete(walker) && walker.toZ !== plan.aisle[0]!.z) dropped.add(outing!.hangout.key)
      if (rest?.pose === "read" && holds.has(walker)) read.add(rest)
    }
  })
  expect([...dropped]).toEqual([])
  expect(read.size).toBeGreaterThan(15)
})

test("in the Boiler Room, guests come and go by the ladder as well as by the door, one at a time, and only vanish in the ceiling", async () => {
  const { plan, visitors } = await boilerRoom()
  const top = plan.ladder![2]!
  const [came, went, vanished] = [new Set<object>(), new Set<object>(), new Set<string>()]
  let most = 0
  watch(visitors, 1200, () => {
    const climbers = visitors.all.filter((walker) => !walker.rest && currentStep(walker)?.gait === "climb")
    most = Math.max(most, climbers.length)
    for (const { outing, toY } of climbers) (toY > 1 ? went : came).add(outing!)
    for (const walker of visitors.all)
      if (isAway(walker)) vanished.add([walker.toX, walker.toY, walker.toZ].map((each) => each.toFixed(1)).join())
  })
  expect(most).toBe(1)
  expect(came.size).toBeGreaterThan(8)
  expect(went.size).toBeGreaterThan(8)
  expect(vanished).toEqual(
    new Set([top, plan.aisle[0]!].map(({ x, y, z }) => [x, y, z].map((each) => each.toFixed(1)).join())),
  )
  // The hole that it climbs into has a lid over its head, a Santa hat on that included, and a board from its feet up before it.
  expect(surfaceOf(trianglesOf("rooms/boilerRoom"))([top.x, top.y, top.z], 2) - top.y).toBeGreaterThan(0.6)
  const board = edgePointsOf("rooms/boilerRoom", 0.1).flatMap(([x, up, z]) =>
    Math.abs(x - top.x) < 0.6 && z > top.z + 0.2 && z < top.z + 0.5 && up > 2 ? [up] : [],
  )
  expect(Math.min(...board)).toBeLessThan(top.y)
  expect(Math.max(...board)).toBeGreaterThan(top.y + 0.6)
})

test("in the Boiler Room, the green door swings out of the way of whoever comes or goes, and is closed for nobody", async () => {
  const { visitors, parts } = await boilerRoom()
  const [side, wall] = [-1 * 1.55, -2.2 * 1.55]
  let [closest, passed, closed] = [Infinity, 0, 0]
  watch(visitors, 600, () => {
    const planks = [0x769c80, 0x6a9174, 0x7da488, 0x6f967a, 0x7aa184].flatMap(parts)
    const near = visitors.all
      .filter((walker) => !isAway(walker))
      .map((walker) => {
        const at = { x: 0, y: 0, z: 0 }
        visitors.locate(walker, at)
        return at
      })
      .filter(({ x, y, z }) => y < 1 && Math.hypot(x - side, z - wall) < 2.5)
    for (const { x, z } of near.filter((each) => Math.hypot(each.x - side, each.z - wall) < 1)) {
      passed++
      closest = Math.min(closest, ...planks.map((plank) => Math.hypot(plank.x - x, plank.z - z)))
    }
    if (near.length > 0) return
    closed++
    for (const { z } of planks) expect(Math.abs(z - wall)).toBeLessThan(0.1)
  })
  expect(passed).toBeGreaterThan(30)
  expect(closed).toBeGreaterThan(30)
  expect(closest).toBeGreaterThan(0.2)
})
