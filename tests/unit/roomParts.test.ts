import * as THREE from "three"
import { expect, test } from "vitest"
import { Bits } from "../../src/render/held"
import { BEAT, POSES, STANDING } from "../../src/render/poses"
import { addRoomParts } from "../../src/render/roomParts"
import { solidsOf, surfaceUnder, trianglesOf } from "./glb"
import { drawn } from "./stage"

/** Where the lights of a room's floor are after so many seconds, and in which colors, without the paler rings on them. */
function lightsOf(room: Parameters<typeof addRoomParts>[1], time: number) {
  const bits = new Bits(60)
  addRoomParts(bits, room, time, { all: [], lounge: undefined })
  const lights = bits.meshes.filter(
    ({ material, geometry }) =>
      material instanceof THREE.MeshBasicMaterial && !(geometry instanceof THREE.CylinderGeometry),
  )
  return lights.flatMap((mesh) =>
    Array.from({ length: mesh.count }, (_, i) => {
      const [matrix, color] = [new THREE.Matrix4(), new THREE.Color()]
      mesh.getMatrixAt(i, matrix)
      mesh.getColorAt(i, color)
      return { matrix, color: color.getHex(), isHalf: mesh.geometry instanceof THREE.ExtrudeGeometry }
    }),
  )
}

const lit = (...at: Parameters<typeof lightsOf>) => lightsOf(...at).map(({ color }) => color)

test("the Night Club's floor changes on every beat that the dancers move to, and never flashes fast", () => {
  const pictures = Array.from({ length: 40 * 60 }, (_, i) => lit("nightClub", i / 60))
  for (const tiles of pictures) expect(tiles).toHaveLength(24)
  const changes = pictures.slice(1).flatMap((tiles, i) => {
    const changed = tiles.filter((color, k) => color !== pictures[i]![k]).length
    expect([0, tiles.length]).toContain(changed) // all at once
    return changed ? [(i + 1) / 60] : []
  })
  const gaps = changes.slice(1).map((time, i) => time - changes[i]!)
  for (const gap of gaps) expect(Math.abs(gap - Math.PI / BEAT)).toBeLessThan(0.03)
  expect(Math.min(...gaps)).toBeGreaterThan(0.6) // three flashes a second can make people ill
})

test("no two tiles side by side have the same color", () => {
  const tiles = lightsOf("nightClub", 5).map(({ color, matrix }) => ({
    color,
    at: new THREE.Vector3().setFromMatrixPosition(matrix),
  }))
  const beside = tiles.flatMap((tile) =>
    tiles.filter(({ at }) => at !== tile.at && at.distanceTo(tile.at) < 0.9).map((other) => [tile, other]),
  )
  expect(beside.length).toBeGreaterThan(40)
  expect(beside.filter(([one, other]) => one!.color === other!.color)).toEqual([])
})

/** How a dancer holds itself after so many seconds. */
const stanceAt = (time: number) => {
  const stance = { ...STANDING }
  POSES.dance(time, stance)
  return stance
}

test("the dance starts over after a whole number of beats", () => {
  const round = (12 * Math.PI) / BEAT
  for (const time of [0.5, 2.9, 5.1, 7.7]) {
    const [now, later] = [stanceAt(time), stanceAt(time + round)]
    for (const part of Object.keys(now) as (keyof typeof now)[]) expect(later[part]).toBeCloseTo(now[part])
  }
})

test("a room without a dance floor has no such lights", () => expect(lit("bookRoom", 3)).toEqual([]))

test("each light of the Night Club's floor lies right on a tile of the model, corner to corner", () => {
  const triangles = trianglesOf("rooms/nightClub")
  // The corners of a tile, and of one that is cut in half.
  const corners = [-0.44, 0.44].flatMap((x) => [-0.44, 0.44].map((z) => [x, z] as const))
  const half = [
    [-0.44, -0.44],
    [-0.44, 0.35],
    [0.35, -0.44],
  ] as const
  const over = lightsOf("nightClub", 0).flatMap(({ matrix, isHalf }) =>
    (isHalf ? half : corners).map(([x, z]) => {
      const top = new THREE.Vector3(x, 0.5, z).applyMatrix4(matrix)
      return top.y - surfaceUnder(triangles, [top.x, top.y, top.z], 0.1)
    }),
  )
  expect(Math.min(...over)).toBeGreaterThan(0.001) // or the tile hides it
  expect(Math.max(...over)).toBeLessThan(0.01)
})

test("the Ski Lodge's cuckoo comes out of its clock twice a minute, for some seconds", () => {
  const beaks = Array.from({ length: 1200 }, (_, i) => {
    const bits = new Bits(40)
    addRoomParts(bits, "skiLodge", i / 10, { all: [], lounge: undefined })
    return drawn(bits.meshes.find(({ geometry }) => geometry.type === "ConeGeometry")!)[0]
  })
  expect(beaks.filter((beak, i) => beak && !beaks[i - 1])).toHaveLength(4)
  expect(beaks.filter(Boolean).length / 10 / 4).toBeCloseTo(4.5, 0)
  // When it is all the way out, the clock is right behind it.
  const { x, y, z } = beaks[140]!
  expect(solidsOf("rooms/skiLodge")([x, y, z - 0.32])).toBe(true)
})
