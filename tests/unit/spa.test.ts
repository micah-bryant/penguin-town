import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { loadRoom } from "../../src/render/assets"
import { Bits } from "../../src/render/held"
import { SPRINT, sprinting } from "../../src/render/poses"
import { addRoomParts, movePieces } from "../../src/render/roomParts"
import type { Walker } from "../../src/sim/cast"
import { ROOMS } from "../../src/sim/rooms"
import { Visitors } from "../../src/sim/visitors"
import { loadFromDisk, surfaceOf, trianglesOf } from "./glb"
import { seedChance } from "./luck"
import { dist } from "./walks"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false })) // which reads the page's address

// What moves in the Spa when somebody uses it.

beforeEach(() => {
  seedChance()
  loadFromDisk()
})
afterEach(() => void vi.restoreAllMocks())

/** Somebody at a place of the Spa, and what is drawn then: how large each part is, and where. */
async function drawnFor(activity: string, which = 0) {
  const { plan } = await loadRoom("spa")
  const place = plan.spots.filter((spot) => spot.activity === activity)[which]!
  const bits = new Bits(200)
  return {
    place,
    at(pose: string | undefined, time: number) {
      const guest = { rest: pose && { pose, time }, toX: place.x, toZ: place.z } as unknown as Walker
      bits.clear()
      addRoomParts(bits, "spa", time, { all: [guest], lounge: undefined })
      return bits.meshes.flatMap((mesh) =>
        Array.from({ length: mesh.count }, (_, i) => {
          const [matrix, at, size] = [new THREE.Matrix4(), new THREE.Vector3(), new THREE.Vector3()]
          mesh.getMatrixAt(i, matrix)
          matrix.decompose(at, new THREE.Quaternion(), size)
          return { at, size, form: mesh.geometry.type }
        }),
      )
    },
  }
}

test("the Spa's lift opens for whoever comes or goes, its leaves out of sight, and shuts again", async () => {
  const { plan, pieces } = await loadRoom("spa")
  const visitors = new Visitors(plan, ROOMS.spa!)
  const [inside, before] = plan.aisle
  const door = { x: (inside!.x + before!.x) / 2, y: 0, z: (inside!.z + before!.z) / 2 }
  const at = { x: 0, y: 0, z: 0 }
  const [open, shut]: number[][] = [[], []]
  const outward = new THREE.Vector3(before!.x - inside!.x, 0, before!.z - inside!.z).normalize()
  const leftward = new THREE.Vector3(-outward.z, 0, outward.x) // as seen from the room
  let [slanted, apart] = [0, Infinity]
  const between = () => dist(pieces["liftLeft"]!.position, pieces["liftRight"]!.position)
  const closed = between()
  let [last, jump] = [closed, 0]
  for (let time = 0; time < 300; time += 1 / 60) {
    visitors.advance(1 / 60)
    movePieces("spa", pieces, visitors.clock, visitors)
    if (time > 0) jump = Math.max(jump, Math.abs(between() - last))
    last = between()
    const near = visitors.all
      .filter(({ rest }) => !rest)
      .map((walker) => {
        visitors.locate(walker, at)
        return dist(at, door)
      })
    const nearest = Math.min(...near)
    if (nearest < 0.3) {
      open!.push(between() - closed)
      // They slide straight behind its frame.
      const way = pieces["liftLeft"]!.position.clone().sub(pieces["liftRight"]!.position)
      slanted = Math.max(slanted, Math.abs(way.dot(outward)))
      apart = Math.min(apart, way.dot(leftward))
    } else if (nearest > 1.5) shut!.push(between() - closed)
  }
  expect(open!.length).toBeGreaterThan(20)
  expect(Math.min(...open!)).toBeGreaterThan(0.6) // wider than a penguin with its flippers out
  expect(slanted).toBeLessThan(0.02)
  expect(apart).toBeGreaterThan(0.6) // the left one to the left
  expect(shut!.length).toBeGreaterThan(20)
  expect(Math.max(...shut!)).toBeCloseTo(0)
  expect(jump).toBeLessThan(0.15) // it slides, also once somebody has vanished in it
})

test("a treadmill's belt runs toward its back as fast as its runner steps, stops once that has slipped, and never jumps", async () => {
  for (const which of [0, 1]) {
    const { place, at } = await drawnFor("sprint", which)
    /** The bars on this belt, from its front to its back. */
    const bars = (pose: string | undefined, time: number) =>
      at(pose, time)
        .filter((each) => Math.abs(each.at.x - place.x) < 0.1)
        .map((each) => each.at.z)
    const apart = bars(undefined, 0)[1]! - bars(undefined, 0)[0]!
    /** How far they have moved between two moments, at most by half of how far they are apart. */
    const moved = (from: number, to: number) => {
      const gone = (((bars("sprint", to)[1]! - bars("sprint", from)[1]!) % apart) + apart) % apart
      return gone > apart / 2 ? gone - apart : gone
    }
    const speeds = []
    for (let time = 0; time < SPRINT.ends * 2; time += 1 / 60) speeds.push(moved(time, time + 1 / 60) * 60)
    expect(Math.min(...speeds)).toBeGreaterThan(-0.001)
    expect(Math.max(...speeds)).toBeLessThan(1.2)
    const stride = moved(5, 5.1) / (sprinting(5.1).steps - sprinting(5).steps)
    expect(stride).toBeGreaterThan(0.25) // of a tile
    expect(moved(12, 12.1) / (sprinting(12.1).steps - sprinting(12).steps)).toBeCloseTo(stride, 2)
    expect(moved(SPRINT.returns, SPRINT.ends - 0.01)).toBeCloseTo(0)
    expect(bars("stand", 5)).toEqual(bars(undefined, 0)) // without a runner it stands still
    // The bars lie on the belt.
    const surface = surfaceOf(trianglesOf("rooms/spa"))
    for (const { at: bar, size } of at("sprint", 3).filter((each) => Math.abs(each.at.x - place.x) < 0.1)) {
      const up = bar.y + size.y / 2 - surface([bar.x, bar.y + 0.1, bar.z], 0.3)
      expect(up).toBeGreaterThan(0)
      expect(up).toBeLessThan(0.01)
    }
  }
})

test("water falls in the Spa's shower while somebody is under it, and only then", async () => {
  const { place, at } = await drawnFor("shower")
  const drops = (pose: string | undefined, time: number) =>
    at(pose, time).filter(({ form, at: drop }) => form === "CylinderGeometry" && dist(drop, place) < 0.5)
  const falling = drops("sway", 3).filter(({ size }) => size.y > size.x)
  expect(falling.length).toBeGreaterThan(15)
  const heights = falling.map(({ at: drop }) => drop.y - place.y)
  expect(Math.max(...heights)).toBeGreaterThan(1.2) // from the head of the shower
  expect(Math.min(...heights)).toBeLessThan(0.4)
  expect(Math.min(...heights)).toBeGreaterThan(-0.02)
  expect(drops("sway", 3.02)).not.toEqual(drops("sway", 3))
  expect(drops(undefined, 3)).toEqual([])
  const rings = at("sway", 3).filter(({ size, at: ring }) => size.y < size.x / 4 && dist(ring, place) < 0.5)
  expect(rings.length).toBeGreaterThan(2) // where they land
})
