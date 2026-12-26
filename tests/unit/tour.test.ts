import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { islandTour, PENGUINS, REACH } from "../../src/life"
import { RIDE_SECONDS } from "../../src/sim/boat"
import { currentStep, type Walker } from "../../src/sim/cast"
import { PLAY_SPOTS, TOUR_STOPS } from "../../src/sim/layout"
import { hangoutsAt } from "../../src/sim/outdoors"
import { Tour, TOUR } from "../../src/sim/tour"
import { heightAt, isOpen, TOWN, wayTo } from "../../src/sim/town"
import { Walkers } from "../../src/sim/walkers"
import { seedChance } from "./luck"

// The guided tour round the island as it is.

beforeEach(seedChance)
afterEach(() => void vi.restoreAllMocks())

const hangouts = hangoutsAt([...TOWN, ...PLAY_SPOTS], wayTo)
const route = islandTour(hangouts)

const isOnTour = (walker: Walker) => currentStep(walker)?.stay?.tour !== undefined && walker.rest?.seconds === Infinity

const isGuide = (walker: Walker) => currentStep(walker)!.stay!.tour === "guide"

test("the tour goes from tile to open tile, stops at every sight, and comes back to its booth", () => {
  for (const [i, { x, z }] of route.tiles.entries()) {
    expect(isOpen(x, z), `${x}, ${z}`).toBe(true)
    const next = route.tiles[i + 1] ?? { x: x + 1, z }
    expect(Math.abs(next.x - x) + Math.abs(next.z - z)).toBe(1)
  }
  expect(route.stops.size).toBe(TOUR_STOPS.filter(({ look }) => look).length)
  const booth = TOWN.find(({ type }) => type === "toursBooth")!
  for (const end of [route.tiles[0]!, route.tiles.at(-1)!])
    expect(Math.hypot(end.x - booth.x, end.z - booth.z)).toBeLessThan(2.5)
})

test("a guide leads some guests along all of it in a line, and then all of them stroll on", () => {
  const walkers = new Walkers(REACH, (x, z) => Number(isOpen(x, z)), heightAt)
  walkers.settle(PENGUINS, hangouts, RIDE_SECONDS, undefined, route)
  const poses = new Set<string>()
  const last = new Map<Walker, { x: number; y: number; z: number }>()
  let line: Walker[] = []
  let [closest, seconds, furthest, longest, highest, left] = [Infinity, 0, 0, 0, 0, 0]
  for (let time = 0; time < 900 && !(line.length > 0 && !line.some(isOnTour)); time += 0.1) {
    walkers.advance(0.1)
    const now = walkers.all.filter(isOnTour)
    if (now.length === 0) continue
    line = now
    seconds += 0.1
    const [guide, ...guests] = now.toSorted((a, b) => Number(isGuide(b)) - Number(isGuide(a))) as [Walker, ...Walker[]]
    furthest = Math.max(furthest, guide.toX)
    left += walkers.all.filter((walker) => currentStep(walker)?.stay?.tour && walker.rest && !isOnTour(walker)).length
    for (const walker of now) {
      poses.add(walker.rest!.pose)
      const at = { x: 0, y: 0, z: 0 }
      walkers.locate(walker, at)
      const before = last.get(walker) ?? at
      longest = Math.max(longest, Math.hypot(at.x - before.x, at.z - before.z))
      highest = Math.max(highest, Math.abs(at.y - heightAt(at.x, at.z)))
      last.set(walker, at)
    }
    const followers = guests.filter(({ rest }) => guide.rest!.pose === "lead" && rest!.pose === "walk")
    for (const { toX, toZ } of followers) closest = Math.min(closest, Math.hypot(toX - guide.toX, toZ - guide.toZ))
  }
  expect(line.length).toBeGreaterThan(TOUR.guests)
  expect(furthest).toBeGreaterThan(20) // on the other side of the island
  expect(seconds).toBeGreaterThan(route.tiles.length / TOUR.speed)
  expect(poses).toEqual(new Set(["guide", "lead", "walk", "stand", "applaud"]))
  expect(closest).toBeGreaterThan(TOUR.apart * 0.6) // round a corner
  expect(longest).toBeLessThan(TOUR.speed * 0.1 + 0.06) // nobody jumps, though they step aside for others
  expect(highest).toBe(0)
  expect(left).toBe(0) // nobody waits by the booth meanwhile
  expect(line.some(isOnTour)).toBe(false)
})

const standing = (z: number) => ({ fromX: 0, fromZ: z, toX: 0, toZ: z, progress: 0, walked: 0, heading: 0 })

test("behind somebody slower the guide waits a while and goes on, and doesn't do both by turns all the time", () => {
  const tiles = Array.from({ length: 60 }, (_, z) => ({ x: 0, y: 0, z }))
  const slow = standing(3)
  const line = ["guide", "guest", "guest", "guest"].map((tour, i) =>
    Object.assign(standing(-i), {
      outing: { step: 0, hangout: { steps: [{ stay: { tour } }] } },
      rest: { pose: "stand", time: TOUR.waits, seconds: 60 },
    }),
  )
  const all = [...line, slow] as unknown as Walker[]
  const tour = new Tour({ tiles, stops: new Map() })
  const poses: string[] = []
  for (let time = 0; time < 30; time += 1 / 60) {
    slow.fromZ = slow.toZ += TOUR.speed / 120
    tour.advance(1 / 60, all)
    poses.push(all[0]!.rest!.pose)
  }
  const changes = poses.filter((pose, i) => i > 0 && pose !== poses[i - 1]).length
  expect(changes).toBeGreaterThan(2)
  expect(changes).toBeLessThan(40)
  expect(slow.toZ - all[0]!.toZ).toBeGreaterThan(TOUR.room - 0.05)
})

test("nobody is busy for long right where others come in", () => {
  const inTheWay = hangouts.filter(({ door, steps }) =>
    steps.some(({ x, z, stay }) => stay && stay.seconds > 15 && door && Math.hypot(x - door.x, z - door.z) < 0.45),
  )
  expect(inTheWay.map(({ key }) => key)).toEqual([])
})
