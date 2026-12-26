import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { loadRoom, type Pieces } from "../../src/render/assets"
import { Bits } from "../../src/render/held"
import { addRoomParts, movePieces } from "../../src/render/roomParts"
import { flightAt } from "../../src/sim/beacon"
import { currentStep, type Walker } from "../../src/sim/cast"
import { FLIGHT } from "../../src/sim/pose"
import { type Activity, ROOMS } from "../../src/sim/rooms"
import { Visitors } from "../../src/sim/visitors"
import { loadFromDisk, solidsOf } from "./glb"
import { seedChance } from "./luck"
import { drawn } from "./stage"

beforeEach(() => {
  seedChance()
  loadFromDisk()
})
afterEach(() => vi.restoreAllMocks())

/** Rooms are enlarged after they are built. */
const ENLARGED = 1.55
const at = { x: 0, y: 0, z: 0 }

/** Shows what goes on up there after each step of so many seconds. */
async function watchBeacon(
  { seconds, step = 0.1, only }: { seconds: number; step?: number; only?: Activity },
  look: (visitors: Visitors, pieces: Pieces) => void,
) {
  const { plan, pieces } = await loadRoom("beacon")
  const rules = only ? { visits: [[only]], headcount: [0, 1] as [number, number] } : {}
  const visitors = new Visitors(plan, { ...ROOMS.beacon!, ...rules })
  for (let time = 0; time < seconds; time += step) {
    visitors.advance(step)
    movePieces("beacon", pieces, visitors.clock, visitors)
    look(visitors, pieces)
  }
}
const doing = ({ all }: Visitors, activity: Activity) =>
  all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith(`${activity} `))

/** The highest place of a piece under somebody. */
function under({ toX, toZ }: Pick<Walker, "toX" | "toZ">, piece: THREE.Mesh) {
  piece.updateMatrixWorld()
  const ray = new THREE.Raycaster(new THREE.Vector3(toX, 9, toZ), new THREE.Vector3(0, -1, 0))
  return ray.intersectObject(piece)[0]?.point.y
}

test.each([1 / 60, 0.1, 0.25])(
  "on the Beacon, a flight never jumps in steps of %f s, and the pack hangs in its station before and after it",
  async (step) => {
    const bits = new Bits(300)
    const color = new THREE.Color()
    let last: THREE.Vector3 | undefined
    let [fastest, highest, worn] = [0, 0, 0]
    await watchBeacon({ seconds: 150, step, only: "fly" }, (visitors) => {
      bits.clear()
      addRoomParts(bits, "beacon", visitors.clock, visitors)
      const caps = bits.meshes.flatMap((mesh) =>
        drawn(mesh).filter((_, i) => {
          mesh.getColorAt(i, color)
          return color.getHex() === 0xf0c02e
        }),
      )
      const flyer = doing(visitors, "fly")
      const hasPack = flyer !== undefined && currentStep(flyer)!.gear === "jetpack"
      expect(caps).toHaveLength(hasPack ? 0 : 2) // the one worn is drawn with its wearer
      worn += Number(hasPack)
      const now = flyer && new THREE.Vector3(flyer.toX, flyer.toY, flyer.toZ)
      if (now && last) fastest = Math.max(fastest, now.distanceTo(last) / step)
      if (now) highest = Math.max(highest, now.y)
      last = now
    })
    expect(worn).toBeGreaterThan(20)
    expect(highest).toBeGreaterThan(2.5)
    expect(fastest).toBeLessThan(4.5)
  },
)

test("on the Beacon, whoever flies goes all around the tower and touches nothing, its flames and flippers neither", () => {
  const isSolid = solidsOf("rooms/beacon")
  const sides = new Set<number>()
  const { lifts, lands } = FLIGHT
  for (let time = lifts + 0.8; time < lands - 0.6; time += 0.1) {
    const { x, y, z } = flightAt(time)
    sides.add(Math.floor((Math.atan2(z + 0.58, x + 0.6) / Math.PI) * 4))
    for (const up of [-0.2, 0.1, 0.35, 0.55])
      for (const [aside, before] of [
        [0, 0],
        [0.3, 0],
        [-0.3, 0],
        [0, 0.4],
        [0, -0.4],
      ] as const)
        expect(isSolid([x * ENLARGED + aside, y * ENLARGED + up, z * ENLARGED + before]), `after ${time} s`).toBe(false)
  }
  expect(sides.size).toBe(8)
})

test("on the Beacon, the plate tips up under whoever is about to fly, who stands on it alone", async () => {
  /** How far its feet are from the plate, how steep that is before and after a flight, and how far to the right others are. */
  const [gaps, level, others]: number[][] = [[], [], []]
  let steepest = 0
  await watchBeacon({ seconds: 1200 }, (visitors, { plate }) => {
    const flyer = doing(visitors, "fly")
    const time = flyer?.rest!.time ?? 0
    const tipped = plate!.quaternion.angleTo(new THREE.Quaternion())
    steepest = Math.max(steepest, tipped)
    if (time > FLIGHT.there && time < FLIGHT.lifts) gaps!.push(Math.abs(under(flyer!, plate!)! - flyer!.toY))
    if (time === 0 || time > FLIGHT.level) level!.push(tipped)
    if (!flyer) return
    for (const other of visitors.all) {
      if (other === flyer) continue
      visitors.locate(other, at)
      others!.push(at.x)
    }
  })
  expect(gaps!.length).toBeGreaterThan(100)
  expect(Math.max(...gaps!)).toBeLessThan(0.03)
  expect(Math.max(...level!)).toBeLessThan(0.01)
  expect(Math.max(...others!)).toBeLessThan(2.3 * ENLARGED)
  expect(steepest).toBeGreaterThan(0.35)
})

test("on the Beacon, somebody turns the light off now and then, and on again, and it never flashes", async () => {
  const shining: number[] = []
  const thrown: number[] = []
  let withNobody = 0
  await watchBeacon({ seconds: 1800 }, (visitors, { lens, lever }) => {
    const [glass] = lens!.material as THREE.MeshBasicMaterial[]
    shining.push(glass!.color.r)
    const isOff = glass!.color.r < 0.99
    if (isOff && !doing(visitors, "switch")) withNobody++
    thrown.push(lever!.quaternion.angleTo(new THREE.Quaternion()))
  })
  expect(withNobody).toBe(0)
  const dark = Math.min(...shining)
  expect(thrown[shining.indexOf(dark)]).toBeGreaterThan(2)
  expect(thrown[shining.indexOf(1)]).toBeCloseTo(0)
  const changes = shining.slice(1).map((now, i) => Math.abs(now - shining[i]!))
  expect(Math.max(...changes)).toBeLessThan((1 - dark) / 4)
  const goesOff = shining.flatMap((now, i) => (now < 0.99 && shining[i - 1]! >= 0.99 ? [i / 10] : []))
  expect(goesOff.length).toBeGreaterThan(4)
  expect(Math.min(...goesOff.slice(1).map((now, i) => now - goesOff[i]!))).toBeGreaterThan(10)
  expect(dark).toBeLessThan(0.7)
})

test("on the Beacon, the hatch is up whenever somebody goes through it, and shut otherwise", async () => {
  /** The middle of the wall that it is in, and how high it hangs there. */
  const wall = { x: -1.72 * ENLARGED, z: 0.54 * ENLARGED }
  const heights: number[] = []
  let shut = 0
  await watchBeacon({ seconds: 1200, step: 0.05 }, (visitors, { hatch }) => {
    const isShut = hatch!.quaternion.angleTo(new THREE.Quaternion()) < 0.01
    shut += Number(isShut)
    for (const walker of visitors.all) {
      if (walker.rest) continue
      visitors.locate(walker, at)
      if (Math.hypot(at.x - wall.x, at.z - wall.z) < 0.5)
        heights.push(new THREE.Box3().setFromObject(hatch!, true).min.y)
    }
  })
  expect(heights.length).toBeGreaterThan(20)
  expect(Math.min(...heights)).toBeGreaterThan(0.75) // a penguin with a hat
  expect(shut).toBeGreaterThan(12_000)
})

test("on the Beacon, whoever is at the railing turns to somebody who flies, and waves when that is near", async () => {
  const [near, far] = [new Set<string>(), new Set<string>()]
  await watchBeacon({ seconds: 900 }, (visitors) => {
    const flyer = visitors.all.find(({ rest }) => rest?.pose === "fly")
    if (!flyer) return
    for (const { rest, outing, toX, toZ, heading } of visitors.all) {
      if (!rest || !outing!.hangout.key.startsWith("lookout")) continue
      const [x, z] = [flyer.toX - toX, flyer.toZ - toZ]
      expect(Math.cos(heading - Math.atan2(x, z))).toBeCloseTo(1)
      const distance = Math.hypot(x, z)
      if (distance < 4) near.add(rest.pose)
      if (distance > 6) far.add(rest.pose)
    }
  })
  expect([...near, ...far]).toEqual(["wave", "stand"])
})

test("on the Beacon, whoever flies faces the way it goes", () => {
  for (let time = 10; time < 21; time += 0.5) {
    const [now, next] = [flightAt(time), flightAt(time + 0.05)]
    expect(Math.cos(now.heading - Math.atan2(next.x - now.x, next.z - now.z))).toBeGreaterThan(0.9)
  }
})

test("on the Beacon, clouds roll away over the plate, which is tipped up then, and not under it", async () => {
  const bits = new Bits(300)
  const color = new THREE.Color()
  const over: number[] = []
  await watchBeacon({ seconds: 60, only: "fly" }, (visitors, { plate }) => {
    const time = doing(visitors, "fly")?.rest!.time ?? 0
    if (time < FLIGHT.fires + 0.2 || time > FLIGHT.up - 0.9) return // later it has a trail as well
    bits.clear()
    addRoomParts(bits, "beacon", visitors.clock, visitors)
    const balls = bits.meshes.flatMap((mesh) =>
      drawn(mesh).filter((_, i) => {
        mesh.getColorAt(i, color)
        return color.getHex() === 0xf2f4f8
      }),
    )
    for (const { x, y, z } of balls) {
      const top = under({ toX: x, toZ: z }, plate!)
      if (top !== undefined) over.push(y - top)
    }
  })
  expect(over.length).toBeGreaterThan(20)
  expect(Math.min(...over)).toBeGreaterThan(0)
})

test("on the Beacon, the light is on in the first picture, the only one with less motion", async () => {
  const { plan } = await loadRoom("beacon")
  const first = Array.from({ length: 60 }, () => doing(new Visitors(plan, ROOMS.beacon!), "switch")?.rest!.time)
  const times = first.filter((time) => time !== undefined)
  expect(times.length).toBeGreaterThan(3)
  expect(Math.max(...times)).toBe(0)
})
