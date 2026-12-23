import * as THREE from "three"
import { expect, test, vi } from "vitest"
import {
  createSun,
  followWithShadows,
  ISLAND_SHADOWS,
  ROOM_SHADOWS,
  shadowArea,
  SUN,
  SUN_REACH,
} from "../../src/render/shadows"
import { START_VIEW } from "../../src/render/scene"
import { beyondSnow } from "../../src/sim/coast"
import { hangoutsAt } from "../../src/sim/outdoors"
import { PLAY_SPOTS } from "../../src/sim/layout"
import { catalogEntry, THING_TYPES, type ThingType } from "../../src/sim/catalog"
import { heightAt, TOWN, wayTo } from "../../src/sim/town"
import { edgePointsOf } from "./glb"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false }))

/** How far inside the area with shadows these points all are, on each side as the sun sees it. */
function insideBy(points: THREE.Vector3[]) {
  const camera = new THREE.OrthographicCamera()
  camera.position.set(...SUN)
  camera.lookAt(0, 0, 0)
  camera.updateMatrixWorld()
  const { min, max } = new THREE.Box3().setFromPoints(
    points.map((point) => point.clone().applyMatrix4(camera.matrixWorldInverse)),
  )
  const { left, right, bottom, top } = ISLAND_SHADOWS
  return {
    sides: { left: min.x - left, right: right - max.x, bottom: min.y - bottom, top: top - max.y },
    depth: { near: -max.z - SUN_REACH.near, far: SUN_REACH.far + min.z }, // a camera looks along less and less z
  }
}

const UP = new THREE.Vector3(0, 1, 0)

/** The eight corners of the box round a model. */
function cornersOf(type: ThingType) {
  const { min, max } = new THREE.Box3().setFromPoints(edgePointsOf(type, 1).map((at) => new THREE.Vector3(...at)))
  return [min.x, max.x].flatMap((x) =>
    [min.y, max.y].flatMap((y) => [min.z, max.z].map((z) => new THREE.Vector3(x, y, z))),
  )
}

test("all that stands on the island, and penguins wherever they go, have a shadow", () => {
  const corners = new Map(THING_TYPES.map((type) => [type, cornersOf(type)]))
  const things = TOWN.flatMap(({ type, x, z, turn, size, up }) => {
    const place = new THREE.Vector3(x, up ?? (catalogEntry(type).inBank ? 0 : heightAt(x, z)), z)
    const angle = THREE.MathUtils.degToRad(turn)
    return corners.get(type)!.map((at) => at.clone().multiplyScalar(size).applyAxisAngle(UP, angle).add(place))
  })
  const penguins = hangoutsAt([...TOWN, ...PLAY_SPOTS], wayTo).flatMap(({ steps }) =>
    steps.flatMap(({ x, y, z }) => [new THREE.Vector3(x, y, z), new THREE.Vector3(x, y + 0.6, z)]),
  )
  const all = [...things, ...penguins]
  const { reach, high } = ISLAND_SHADOWS.within!
  for (const { x, y, z } of all) {
    expect(Math.max(Math.abs(x), Math.abs(z)), "where shadows are looked for").toBeLessThan(reach)
    expect(y, "where shadows are looked for").toBeLessThan(high)
  }
  const { sides, depth } = insideBy(all)
  for (const [side, room] of Object.entries(sides)) {
    expect(room, `room on the ${side}`).toBeGreaterThan(0.3)
    expect(room, `nothing wasted on the ${side}`).toBeLessThan(3)
  }
  for (const [end, room] of Object.entries(depth)) expect(room, `room at the ${end} end`).toBeGreaterThan(1)
})

/** The island as a camera sees it, on a screen of some shape, that looks at a point from so far off, tilted and turned. */
function lookingAt([x, z]: [number, number], far: number, tilt: number, turn: number, aspect: number) {
  const camera = new THREE.PerspectiveCamera(START_VIEW.fov, aspect, START_VIEW.near, START_VIEW.far)
  const [up, round] = [THREE.MathUtils.degToRad(tilt), THREE.MathUtils.degToRad(turn)]
  camera.position.set(
    x + far * Math.sin(up) * Math.sin(round),
    far * Math.cos(up),
    z + far * Math.sin(up) * Math.cos(round),
  )
  camera.lookAt(x, 0, z)
  camera.updateMatrixWorld()
  return camera
}

const VIEWS = [8, 20, 45, 88, 130].flatMap((far) =>
  [0, 38, 76].flatMap((tilt) =>
    [0, 70, 200].flatMap((turn) =>
      [0.46, 1.8].flatMap((aspect) =>
        (
          [
            [0, 4],
            [30, -8],
            [-25, 10],
          ] as [number, number][]
        ).map((at) => ({ at, far, tilt, turn, aspect })),
      ),
    ),
  ),
)
const areaFor = (camera: THREE.Camera) => shadowArea(camera, ISLAND_SHADOWS, { left: 0, right: 0, bottom: 0, top: 0 })

test("wherever the camera is, all the ground in the picture has its shadows, in a map of the same shape", () => {
  const { left, right, bottom, top } = ISLAND_SHADOWS
  const sun = new THREE.OrthographicCamera()
  sun.position.set(...SUN)
  sun.lookAt(0, 0, 0)
  sun.updateMatrixWorld()
  let looked = 0
  for (const { at, far, tilt, turn, aspect } of VIEWS) {
    const camera = lookingAt(at, far, tilt, turn, aspect)
    const area = areaFor(camera)
    expect((area.right - area.left) / (area.top - area.bottom)).toBeCloseTo((right - left) / (top - bottom), 6)
    // Points all over the picture, on the ground and as high as a roof.
    for (let i = 0; i <= 10; i++)
      for (let j = 0; j <= 10; j++)
        for (const up of [0, 5]) {
          const ray = new THREE.Vector3(i / 5 - 1, j / 5 - 1, 0.5).unproject(camera).sub(camera.position)
          const share = (up - camera.position.y) / ray.y
          const point = camera.position.clone().addScaledVector(ray, share)
          if (share < 0 || beyondSnow(point.x, point.z) > 0) continue
          looked++
          const seen = point.applyMatrix4(sun.matrixWorldInverse)
          const isIn = seen.x > area.left && seen.x < area.right && seen.y > area.bottom && seen.y < area.top
          expect(isIn, `${i}, ${j}, ${up} high, from ${far} at ${at.join()}, ${tilt} and ${turn} degrees`).toBe(true)
        }
  }
  expect(looked).toBeGreaterThan(1000)
})

test("shadows are sharp enough to tell what casts them, from far and near, and take little memory", () => {
  const { left, right, bottom, top, sharpness } = ISLAND_SHADOWS
  const across = (right - left) * sharpness
  expect((across * (top - bottom) * sharpness * 3) / 1e6, "MB").toBeLessThan(5.5)
  const dot = (camera: THREE.Camera) => (areaFor(camera).right - areaFor(camera).left) / across
  expect(dot(lookingAt([0, 0], 8, 45, 0, 1.8))).toBeLessThan(0.02) // a penguin is 0.34 wide
  expect(dot(lookingAt([0, 0], 30, 45, 0, 1.8))).toBeLessThan(0.05)
  // From the start, a dot of the map is about as large as one of the screen: this many there are to a tile.
  const [, up, back] = START_VIEW.position
  const onScreen = 1000 / (2 * Math.hypot(up, back) * Math.tan(THREE.MathUtils.degToRad(START_VIEW.fov / 2)))
  expect(1 / sharpness).toBeLessThan(1.1 / onScreen)
})

test("the area with shadows moves by whole dots, so that their edges don't crawl", () => {
  const dots = createSun(ISLAND_SHADOWS).shadow.mapSize.x
  for (let x = 0; x < 3; x += 0.13) {
    const area = areaFor(lookingAt([x, 0], 20, 45, 0, 1.8))
    const dot = (area.right - area.left) / dots
    for (const side of [area.left, area.bottom])
      expect(Math.abs(side / dot - Math.round(side / dot))).toBeLessThan(1e-6)
  }
})

test("the sun's shadow map covers what the camera sees, and thin layers of paint cast no shadow in it", () => {
  const sun = createSun(ISLAND_SHADOWS)
  const { mapSize, camera } = sun.shadow
  const size = mapSize.clone()
  for (const far of [8, 130]) {
    const view = lookingAt([0, 0], far, 45, 0, 1.8)
    followWithShadows(sun, view, ISLAND_SHADOWS)
    const { left, right, bottom, top } = areaFor(view)
    expect(camera).toMatchObject({ left, right, bottom, top })
    expect(sun.shadow.normalBias).toBeGreaterThanOrEqual(0.07)
    expect(sun.shadow.normalBias).toBeGreaterThan((right - left) / size.x)
    expect(mapSize).toEqual(size)
  }
})

test("in a room, the walls hardly shade the floor, and penguins still have a shadow to one side", () => {
  const [x, y, z] = createSun(ROOM_SHADOWS).position.toArray()
  const [wall, penguin] = [1.9 * 1.55, 0.46]
  expect((wall * Math.abs(x)) / y).toBeLessThan(0.7) // of the 5 from there to the middle
  expect((penguin * Math.abs(x)) / y).toBeGreaterThan(0.08)
  expect(z, "it shines in where the wall is left out").toBeGreaterThan(0)
})
