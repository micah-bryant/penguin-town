import * as THREE from "three"
import { expect, test } from "vitest"
import { loadRoom } from "../../src/render/assets"
import { Bits } from "../../src/render/held"
import { addMoving, type MovingName } from "../../src/render/moving"
import { GREEN } from "../../src/sim/pets"
import { type RoomName, ROOMS } from "../../src/sim/rooms"
import { Visitors } from "../../src/sim/visitors"
import { loadFromDisk, solidsOf, surfaceOf, trianglesOf } from "./glb"

loadFromDisk()

interface Piece {
  form: string
  at: THREE.Vector3
  size: THREE.Vector3
  /** Which way its top points. */
  up: THREE.Vector3
  color: number
}

/** What a room has of something that moves by itself, and all pieces that are drawn of that after so many seconds. */
async function movingIn(room: RoomName, what: MovingName) {
  const marks = (await loadRoom(room)).moving.filter((each) => each.what === what)
  const piecesAt = (time: number): Piece[] => {
    const bits = new Bits(200)
    addMoving(bits, marks, time)
    return bits.meshes.flatMap((mesh) =>
      Array.from({ length: mesh.count }, (_, i) => {
        const [matrix, color] = [new THREE.Matrix4(), new THREE.Color()]
        mesh.getMatrixAt(i, matrix)
        mesh.getColorAt(i, color)
        const at = new THREE.Vector3().setFromMatrixPosition(matrix)
        const size = new THREE.Vector3().setFromMatrixScale(matrix)
        const up = new THREE.Vector3().setFromMatrixColumn(matrix, 1).normalize()
        return { form: mesh.geometry.type, at, size, up, color: color.getHex() }
      }),
    )
  }
  return { marks, piecesAt }
}

/** The times of so many seconds, a sixtieth apart. */
const during = (seconds: number) => Array.from({ length: seconds * 60 }, (_, i) => i / 60)
const farthest = (from: Piece[], to: Piece[]) => Math.max(...from.map(({ at }, i) => at.distanceTo(to[i]!.at)))
const numbers = (pieces: Piece[]) => pieces.map(({ color }) => color).join()

test.each([
  ["nightClub", 12],
  ["danceLounge", 4],
  ["lighthouse", 13],
  ["spa", 4],
] as const)("in the %s room, all %i cones of the loudspeakers swell a little twice a second", async (room, count) => {
  const { marks, piecesAt } = await movingIn(room, "loudspeaker")
  expect(marks).toHaveLength(count)
  const isSolid = solidsOf(`rooms/${room}`)
  for (const { at, up } of piecesAt(0)) {
    expect(Math.abs(up.y)).toBeLessThan(0.2) // it faces the room
    expect(isSolid(at.addScaledVector(up, -0.03).toArray())).toBe(true) // on the front of its box
  }
  for (const [i, { size }] of marks.entries()) {
    const swells = during(3).map((time) => piecesAt(time)[i]!.size.x / size - 1)
    expect(swells[0]).toBeCloseTo(0)
    expect(Math.min(...swells)).toBeGreaterThan(-0.001)
    expect(Math.max(...swells)).toBeCloseTo(0.09, 2)
    expect(swells.filter((swell, k) => swell > 0.05 && swells[k - 1]! <= 0.05)).toHaveLength(6)
  }
})

test("the Ski Lodge's fire never holds still, never jumps, and stays in its fireplace", async () => {
  const { marks, piecesAt } = await movingIn("skiLodge", "fire")
  expect(marks).toHaveLength(1)
  const { x, y, z, size } = marks[0]!
  const tops = during(10).map(
    (time) =>
      Math.max(
        ...piecesAt(time)
          .slice(0, 9)
          .map((flame) => flame.size.y),
      ) / size,
  )
  expect(Math.max(...tops) - Math.min(...tops)).toBeGreaterThan(0.4)
  for (let k = 30; k < tops.length; k++) expect(new Set(tops.slice(k - 30, k)).size).toBeGreaterThan(20)
  expect(Math.max(...tops.slice(1).map((top, k) => Math.abs(top - tops[k]!)))).toBeLessThan(0.06)
  for (const flame of during(10).flatMap(piecesAt)) {
    expect(Math.hypot(flame.at.x - x, flame.at.z - z)).toBeLessThan(0.35 * size)
    expect(flame.at.y + flame.size.y - y).toBeLessThan(0.5 * 1.55) // the top of its arch
  }
})

test("the Night Club's neon penguin takes one of four steps on each beat, on its sign", async () => {
  const { marks, piecesAt } = await movingIn("nightClub", "neonDancer")
  expect(marks).toHaveLength(1)
  const { x, y, z } = marks[0]!
  const steps = during(12).map((time) =>
    piecesAt(time)
      .map(({ at }) =>
        at
          .toArray()
          .map((each) => each.toFixed(3))
          .join(),
      )
      .join(";"),
  )
  expect(new Set(steps).size).toBe(4)
  const changes = steps.flatMap((step, k) => (k > 0 && step !== steps[k - 1] ? [k / 60] : []))
  expect(changes.length).toBeGreaterThan(15)
  expect(Math.min(...changes.slice(1).map((time, k) => time - changes[k]!))).toBeGreaterThan(0.6)
  const far = during(12).map((time) =>
    Math.max(...piecesAt(time).map(({ at }) => at.distanceTo(new THREE.Vector3(x, y, z)))),
  )
  expect(Math.max(...far)).toBeLessThan(0.41) // on the sign
  expect(Math.min(...far)).toBeGreaterThan(0.25)
})

test("a green pet bounces on the right loudspeaker of the Night Club all the time", async () => {
  const visitors = new Visitors((await loadRoom("nightClub")).plan, ROOMS.nightClub!)
  const [pet] = [...visitors.residents.values()]
  expect(pet!.color).toBe(GREEN)
  expect(pet!.x).toBeGreaterThan(0)
  // At Christmas, there is snow on the other ones.
  const top = surfaceOf(["rooms/nightClub", "holiday/rooms/nightClub"].flatMap((name) => trianglesOf(name)))(
    [pet!.x, pet!.y, pet!.z],
    0.2,
  )
  expect(Math.abs(pet!.y - top)).toBeLessThan(0.02)
  expect(top).toBeGreaterThan(1)
  const from = pet!.hops
  for (let k = 0; k < 600; k++) visitors.advance(1 / 60)
  expect(pet!.hops - from).toBeGreaterThan(15)
})

test("the window in the Dance Lounge's floor is open down to a dance floor, where tiles change and dancers move", async () => {
  const { marks, piecesAt } = await movingIn("danceLounge", "danceFloor")
  expect(marks).toHaveLength(1)
  const { x, y, z } = marks[0]!
  const body = surfaceOf(trianglesOf("rooms/danceLounge").filter((each) => each.some(([, up]) => up < 0.012 * 1.55)))
  for (const [right, ahead] of [
    [0, 0],
    [0.75, 0],
    [-0.75, 0],
    [0, 0.5],
    [0, -0.5],
  ] as const)
    // prettier-ignore
    expect(body([x + right, 0, z + ahead], 0.01)).toBeCloseTo(y, 1)
  expect(y).toBeLessThan(-0.2)

  const split = (time: number) => {
    const all = piecesAt(time)
    return {
      tiles: all.filter(({ form }) => form === "BoxGeometry"),
      dancers: all.filter(({ form }) => form !== "BoxGeometry"),
    }
  }
  const pictures = during(8).map(split)
  const colors = pictures.map(({ tiles }) => numbers(tiles))
  const changes = colors.flatMap((each, k) => (k > 0 && each !== colors[k - 1] ? [k / 60] : []))
  expect(changes.length).toBeGreaterThan(9)
  expect(Math.min(...changes.slice(1).map((time, k) => time - changes[k]!))).toBeGreaterThan(0.6)
  for (const { dancers } of pictures) {
    for (const { at, size } of dancers) {
      expect(at.y + size.y / 2).toBeLessThan(0) // under the glass
      expect(Math.hypot((at.x - x) / 0.57, (at.z - z) / 0.38)).toBeLessThan(1.55)
    }
  }
  const moved = pictures.map(({ dancers }) => farthest(dancers, pictures[0]!.dancers))
  expect(Math.max(...moved)).toBeGreaterThan(0.1)
  expect(Math.max(...pictures.slice(1).map(({ dancers }, k) => farthest(dancers, pictures[k]!.dancers)))).toBeLessThan(
    0.03,
  )
})
