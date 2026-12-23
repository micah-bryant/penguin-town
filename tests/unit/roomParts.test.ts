import * as THREE from "three"
import { expect, test } from "vitest"
import { Bits } from "../../src/render/held"
import { BEAT, POSES, STANDING } from "../../src/render/poses"
import { addRoomParts } from "../../src/render/roomParts"
import { solidsOf, surfaceUnder, trianglesOf } from "./glb"
import { drawn } from "./stage"

/** The lights in a room after so many seconds. */
function lightsOf(room: Parameters<typeof addRoomParts>[1], time: number) {
  const bits = new Bits(40)
  addRoomParts(bits, room, time, { all: [], lounge: undefined })
  const lights = bits.meshes.find(({ material }) => material instanceof THREE.MeshBasicMaterial)!
  expect(bits.meshes.every((mesh) => mesh === lights || mesh.count === 0)).toBe(true)
  return lights
}

/** The color of each of them. */
function lit(...at: Parameters<typeof lightsOf>) {
  const lights = lightsOf(...at)
  return Array.from({ length: lights.count }, (_, i) => {
    const color = new THREE.Color()
    lights.getColorAt(i, color)
    return color.getHex()
  })
}

test("the Night Club's floor changes on every beat that the dancers move to, and never flashes fast", () => {
  const pictures = Array.from({ length: 40 * 60 }, (_, i) => lit("nightClub", i / 60))
  for (const tiles of pictures) expect(tiles).toHaveLength(20)
  const changes = pictures.slice(1).flatMap((tiles, i) => (tiles.join() === pictures[i]!.join() ? [] : [(i + 1) / 60]))
  const gaps = changes.slice(1).map((time, i) => time - changes[i]!)
  for (const gap of gaps) expect(Math.abs(gap - Math.PI / BEAT)).toBeLessThan(0.03)
  expect(Math.min(...gaps)).toBeGreaterThan(0.6) // three flashes a second can make people ill
})

test("no two tiles side by side have the same color", () => {
  const lights = lightsOf("nightClub", 5)
  const matrix = new THREE.Matrix4()
  const tiles = lit("nightClub", 5).map((color, i) => {
    lights.getMatrixAt(i, matrix)
    return { color, at: new THREE.Vector3().setFromMatrixPosition(matrix) }
  })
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
  const lights = lightsOf("nightClub", 0)
  const matrix = new THREE.Matrix4()
  const corners = [-0.49, 0.49].flatMap((x) => [-0.49, 0.49].map((z) => [x, z] as const))
  const over = Array.from({ length: lights.count }, (_, i) => {
    lights.getMatrixAt(i, matrix)
    return corners.map(([x, z]) => {
      const top = new THREE.Vector3(x, 0.5, z).applyMatrix4(matrix)
      return top.y - surfaceUnder(triangles, [top.x, top.y, top.z], 0.1)
    })
  }).flat()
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
