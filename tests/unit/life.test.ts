import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { SKATEBOARD_HEIGHT } from "../../src/render/crowd"
import { seedChance } from "./luck"
import { seenFrom } from "../../src/sim/shapes"
import { heightAt, isOnBank, TOWN } from "../../src/sim/town"
import { drawn, startLife } from "./stage"

vi.mock("../../src/render/snowfall", () => ({ createSnowfall: () => ({ snow: new THREE.Group(), fall: () => {} }) }))

beforeEach(seedChance)
afterEach(() => {
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

/** Where each of the things drawn stands, and which way is up for it. */
function standing(mesh: THREE.InstancedMesh) {
  return Array.from({ length: mesh.count }, (_, i) => {
    const matrix = new THREE.Matrix4()
    mesh.getMatrixAt(i, matrix)
    const at = new THREE.Vector3().setFromMatrixPosition(matrix)
    return { at, up: new THREE.Vector3().setFromMatrixColumn(matrix, 1).normalize() }
  })
}

test("a penguin skating up a ramp leans with its board, and stands on top of it", () => {
  const { advance, penguins, gearMesh } = startLife()
  const boards = gearMesh("skateboard")
  let steep = 0
  for (let frame = 0; frame < 4000 && steep < 50; frame++) {
    advance(0.05)
    // Those carried under an arm are on edge, facing neither up nor down.
    const tilted = standing(boards).filter(({ up }) => up.y > 0.01 && up.y < 0.7)
    const riders = tilted.length > 0 ? standing(penguins) : []
    for (const board of tilted) {
      steep++
      const feet = board.at.clone().addScaledVector(board.up, SKATEBOARD_HEIGHT)
      const rider = riders.toSorted((a, b) => a.at.distanceTo(feet) - b.at.distanceTo(feet))[0]!
      expect(rider.at.distanceTo(feet)).toBeLessThan(0.03)
      expect(rider.up.dot(board.up)).toBeGreaterThan(0.9)
    }
  }
  expect(steep).toBeGreaterThan(10)
})

test("penguins strolling over the Town's terrace are drawn on top of it", () => {
  const { penguins, advance } = startLife()
  let [up, sunk] = [0, 0]
  for (let i = 0; i < 300; i++) {
    advance(0.1)
    for (const { x, y, z } of drawn(penguins)) {
      if (heightAt(x, z) < 0.14 || isOnBank(x, z)) continue
      if (y < 0.1) sunk++
      else up++
    }
  }
  // Those on their way over the steps are in between.
  expect(sunk / up).toBeLessThan(0.02)
  expect(up).toBeGreaterThan(1000)
})

test("penguins have a snowball fight at the Snow Forts, two in each fort", () => {
  const forts = TOWN.find(({ type }) => type === "snowForts")!
  // From the middle of the forts, to the right and to the front.
  const spots = {
    red: [
      [-1.63, 1.74],
      [-0.71, 2.26],
    ],
    blue: [
      [0.65, -1.01],
      [1.4, -0.56],
    ],
  }
  const { penguins, bits, advance } = startLife()
  /** What has been seen at some time: both of a fort at once, and a snowball in the air between the forts. */
  const seen = { red: false, blue: false, ball: false }
  for (let i = 0; i < 3000 && Object.values(seen).includes(false); i++) {
    const at = drawn(penguins).map(({ x, z }) => seenFrom(forts, [x, z]))
    for (const fort of ["red", "blue"] as const)
      seen[fort] ||= spots[fort].every(([right, front]) =>
        at.some(([x, z]) => Math.hypot(x - right! * forts.size, z - front! * forts.size) < 0.05),
      )
    seen.ball ||= bits.flatMap(drawn).some(({ x, y, z }) => {
      const [right, front] = seenFrom(forts, [x, z])
      return y > 0.5 && Math.abs(right) < 0.4 * forts.size && Math.abs(front) < forts.size // not one thrown at the target on the clock
    })
    advance(0.2)
  }
  expect(seen).toEqual({ red: true, blue: true, ball: true })
})
