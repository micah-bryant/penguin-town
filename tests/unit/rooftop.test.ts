import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { loadRoom, type Pieces } from "../../src/render/assets"
import { Bits } from "../../src/render/held"
import { addMoving } from "../../src/render/moving"
import { addRoomParts, movePieces } from "../../src/render/roomParts"
import { SHOT, shotAt } from "../../src/sim/cannon"
import { RED } from "../../src/sim/pets"
import { type RoomEntry, ROOMS } from "../../src/sim/rooms"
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
/** The mouth of the cannon, and the cloud, as in blender/rooms/rooftop.py. */
const MOUTH = new THREE.Vector3(2.7, 0.75, -0.45).multiplyScalar(ENLARGED)
const CLOUD = new THREE.Vector3(1.9, 1.3, -2.98).multiplyScalar(ENLARGED)

const open = async (rules: Partial<RoomEntry> = {}) => {
  const { plan, pieces, moving } = await loadRoom("rooftop")
  return { visitors: new Visitors(plan, { ...ROOMS.rooftop, ...rules }), pieces, moving }
}
const petOf = ({ residents }: Visitors) => [...residents.values()][0]!

test.each([1 / 60, 0.1, 0.25])(
  "on the Rooftop, a red pet is fired up to the cloud and comes back without a jump, in steps of %f s",
  async (step) => {
    const { visitors } = await open()
    const pet = petOf(visitors)
    expect(pet.color).toBe(RED)
    // The first picture already has it in the cannon, with its eyes over the rim.
    expect(Math.hypot(pet.x - MOUTH.x, pet.z - MOUTH.z)).toBeLessThan(0.05)
    expect(Math.abs(pet.y - MOUTH.y)).toBeLessThan(0.15)
    let [fastest, nearest] = [0, Infinity]
    let last = new THREE.Vector3(pet.x, pet.y, pet.z)
    for (let time = 0; time < SHOT.lasts; time += step) {
      visitors.advance(step)
      const now = new THREE.Vector3(pet.x, pet.y, pet.z)
      fastest = Math.max(fastest, now.distanceTo(last) / step)
      nearest = Math.min(nearest, now.distanceTo(CLOUD))
      last = now
    }
    expect(fastest).toBeLessThan(6)
    expect(nearest).toBeLessThan(0.01)
  },
)

test("on the Rooftop, the pet lives on the platform of the cannon and never touches that from outside", async () => {
  const { visitors } = await open()
  const pet = petOf(visitors)
  const isSolid = solidsOf("rooms/rooftop")
  expect(isSolid([pet.home!.x, pet.home!.y - 0.02, pet.home!.z])).toBe(true)
  const stuck: number[] = []
  while (visitors.clock < SHOT.lasts) {
    visitors.advance(0.05)
    const t = shotAt(visitors.clock)
    const isInTheOpen = (t > SHOT.fires + 0.2 && t < SHOT.there - 0.6) || t > SHOT.leaves || t < SHOT.hops + 0.5
    // All around it, not only its middle.
    const around = [0, 1, 2, 3, 4, 5].map((k) => [Math.sin((k * Math.PI) / 3), Math.cos((k * Math.PI) / 3)] as const)
    if (isInTheOpen && around.some(([x, z]) => isSolid([pet.x + x * 0.11, pet.y + 0.12, pet.z + z * 0.11])))
      stuck.push(t)
  }
  expect(stuck).toEqual([])
})

test("on the Rooftop, those who watch the cannon wave only while the pet is in the air, look at it and stay until it is back; smoke follows only the shot", async () => {
  const { visitors } = await open({ visits: [["lookout"]] })
  const bits = new Bits(400)
  const [waves, smokes, trails] = [
    { up: 0, down: 0 },
    { up: 0, down: 0 },
    { up: 0, down: 0 },
  ]
  const pet = petOf(visitors)
  let [watching, leftEarly] = [0, 0]
  while (visitors.clock < SHOT.lasts * 2) {
    visitors.advance(0.1)
    const t = shotAt(visitors.clock)
    const now = visitors.all.filter(({ rest, outing }) => rest && outing!.hangout.key.startsWith("lookout")).length
    if (t > SHOT.hops + 0.2 && t < SHOT.lands && now < watching) leftEarly++
    watching = now
    bits.clear()
    addRoomParts(bits, "rooftop", visitors.clock, visitors)
    const when = t > SHOT.fires && t < SHOT.lands ? "up" : "down"
    const waving = visitors.all.filter(({ rest }) => rest?.pose === "wave")
    waves[when] += waving.length
    for (const { heading, toX, toZ } of waving)
      expect(Math.cos(heading - Math.atan2(pet.x - toX, pet.z - toZ))).toBeGreaterThan(0.99)
    const puffs = bits.meshes.flatMap(drawn)
    smokes[when] += puffs.filter((at) => at.distanceTo(MOUTH) < 1).length
    trails[when] += puffs.filter(({ y, z }) => y > MOUTH.y + 0.5 && z < MOUTH.z - 1).length
  }
  expect(waves.up).toBeGreaterThan(20)
  expect(leftEarly).toBe(0)
  expect(waves.down).toBe(0)
  expect(smokes.up).toBeGreaterThan(400)
  expect(smokes.down).toBe(0)
  expect(trails.up).toBeGreaterThan(50)
  expect(trails.down).toBe(0)
})

/** How wide the way between the halves of the lift's door is. */
const gapOf = (pieces: Pieces) => pieces["liftRight"]!.position.distanceTo(pieces["liftLeft"]!.position)

test("on the Rooftop, the lift's door slides without a jump as guests come and go", async () => {
  const { visitors, pieces } = await open()
  const gaps: number[] = []
  while (visitors.clock < 200) {
    visitors.advance(1 / 30)
    movePieces("rooftop", pieces, visitors.clock, visitors)
    gaps.push(gapOf(pieces))
  }
  const steps = gaps.slice(1).map((gap, i) => Math.abs(gap - gaps[i]!))
  expect(Math.max(...steps)).toBeGreaterThan(0) // it moves
  expect(Math.max(...steps)).toBeLessThan(0.2)
})

test("on the Rooftop, the lift opens for whoever comes, the air bed drifts, and the records turn", async () => {
  const { visitors, pieces, moving } = await open()
  const [gaps, beds]: [number[], THREE.Vector3[]] = [[], []]
  while (visitors.clock < 200) {
    visitors.advance(0.1)
    movePieces("rooftop", pieces, visitors.clock, visitors)
    gaps.push(gapOf(pieces))
    beds.push(pieces["airBed"]!.position.clone())
  }
  expect(Math.max(...gaps) - Math.min(...gaps)).toBeGreaterThan(0.8)
  const drifts = Math.max(...beds.map((at) => at.distanceTo(beds[0]!)))
  expect(drifts).toBeGreaterThan(0.1)
  expect(drifts).toBeLessThan(0.4)

  const records = moving.filter(({ what }) => what === "record")
  expect(records).toHaveLength(2)
  const at = (time: number) => {
    const bits = new Bits(100)
    addMoving(bits, records, time)
    return bits.meshes.flatMap(drawn)
  }
  const [now, later] = [at(1), at(1.5)]
  expect(Math.max(...now.map((each, i) => each.distanceTo(later[i]!)))).toBeGreaterThan(0.02)
})

test("on the Rooftop, whoever swims is in the water up to the belly, with rings around", async () => {
  const { visitors } = await open()
  const bits = new Bits(400)
  let seen = 0
  while (visitors.clock < 60) {
    visitors.advance(0.1)
    bits.clear()
    addRoomParts(bits, "rooftop", visitors.clock, visitors)
    const rings = bits.meshes.flatMap(drawn)
    for (const { rest, outing, toX, toY, toZ } of visitors.all) {
      if (!rest || !outing!.hangout.key.startsWith("swim ")) continue
      seen++
      const around = rings.filter((at) => Math.hypot(at.x - toX, at.z - toZ) < 0.4)
      expect(around.length).toBeGreaterThan(20)
      // Penguins are 0.46 high.
      expect(around[0]!.y - toY).toBeGreaterThan(0.2)
      expect(around[0]!.y - toY).toBeLessThan(0.32)
    }
  }
  expect(seen).toBeGreaterThan(200)
})
