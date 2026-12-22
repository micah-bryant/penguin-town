import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { SKATEBOARD_HEIGHT } from "../../src/life"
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
  seedChance()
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
  // From the middle of the forts, to the right and to the front: the red fort's two, then the blue one's.
  const spots = [
    [-1.63, 1.74],
    [-0.71, 2.26],
    [0.65, -1.01],
    [1.4, -0.56],
  ]
  let draws = 0
  vi.spyOn(Math, "random").mockImplementation(() => (++draws * 0.618034) % 0.5) // spots fill up before anyone strolls
  const { penguins, bits, advance } = startLife()
  let balls = 0
  for (let i = 0; i < 40; i++) {
    const at = drawn(penguins).map(({ x, z }) => seenFrom(forts, [x, z]))
    for (const [right, front] of spots)
      expect(
        at.some(([x, z]) => Math.hypot(x - right!, z - front!) < 0.05),
        `${right}, ${front}`,
      ).toBe(true)
    balls = Math.max(
      balls,
      bits.flatMap(drawn).filter(({ x, y, z }) => {
        const [right, front] = seenFrom(forts, [x, z])
        return y > 0.5 && Math.abs(right) < 1.7 && Math.abs(front) < 2.3
      }).length,
    )
    advance(0.05)
  }
  expect(balls).toBeGreaterThan(0)
})
