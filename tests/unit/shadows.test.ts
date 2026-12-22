import * as THREE from "three"
import { expect, test, vi } from "vitest"
import { ISLAND_SHADOWS, SUN, SUN_REACH } from "../../src/render/scene"
import { rideAt, RIDE_SECONDS } from "../../src/sim/boat"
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

test("all that stands on the island, and penguins and the boat wherever they go, have a shadow", () => {
  const corners = new Map(THING_TYPES.map((type) => [type, cornersOf(type)]))
  const things = TOWN.flatMap(({ type, x, z, turn, size, up }) => {
    const place = new THREE.Vector3(x, up ?? (catalogEntry(type).inBank ? 0 : heightAt(x, z)), z)
    const angle = THREE.MathUtils.degToRad(turn)
    return corners.get(type)!.map((at) => at.clone().multiplyScalar(size).applyAxisAngle(UP, angle).add(place))
  })
  const penguins = hangoutsAt([...TOWN, ...PLAY_SPOTS], wayTo).flatMap(({ steps }) =>
    steps.flatMap(({ x, y, z }) => [new THREE.Vector3(x, y, z), new THREE.Vector3(x, y + 0.6, z)]),
  )
  const dock = TOWN.find(({ type }) => type === "dock")!
  const boats = Array.from({ length: Math.ceil(RIDE_SECONDS) }, (_, second) => rideAt(dock, second)).flatMap(
    ({ boat, tube }) => [new THREE.Vector3(boat.x, boat.y, boat.z), new THREE.Vector3(tube.x, tube.y + 0.6, tube.z)],
  )
  const { sides, depth } = insideBy([...things, ...penguins, ...boats])
  for (const [side, room] of Object.entries(sides)) {
    expect(room, `room on the ${side}`).toBeGreaterThan(0.3)
    expect(room, `nothing wasted on the ${side}`).toBeLessThan(3)
  }
  for (const [end, room] of Object.entries(depth)) expect(room, `room at the ${end} end`).toBeGreaterThan(1)
})

test("shadows are sharp enough to tell what casts them", () => {
  expect(1 / ISLAND_SHADOWS.sharpness).toBeLessThan(0.05) // a penguin is 0.34 wide
})
