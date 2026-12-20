import { expect, test } from "vitest"
import { Walkers } from "../../src/sim/walkers"

const SIZE = 6

/** Open snow, apart from the given tiles. */
function field(...blocked: string[]) {
  const walls = new Set(blocked)
  const appeal = (x: number, z: number) => (x < 0 || z < 0 || x >= SIZE || z >= SIZE || walls.has(`${x},${z}`) ? 0 : 1)
  return { walls, walkers: new Walkers(SIZE, appeal) }
}

test("penguins keep to free tiles, one step at a time, and never head for the same one", () => {
  const { walls, walkers } = field("2,2", "2,3", "4,1")
  walkers.settle(12)
  expect(walkers.all).toHaveLength(12)
  let steps = 0
  for (let i = 0; i < 2000; i++) {
    walkers.advance(0.1)
    const goals = walkers.all.map(({ toX, toZ }) => `${toX},${toZ}`)
    expect(new Set(goals).size).toBe(goals.length)
    for (const { fromX, fromZ, toX, toZ, progress } of walkers.all) {
      const distance = Math.abs(toX - fromX) + Math.abs(toZ - fromZ)
      expect(distance).toBeLessThanOrEqual(1)
      expect(walls.has(`${toX},${toZ}`)).toBe(false)
      expect(progress).toBeLessThan(1)
      steps += distance
    }
  }
  expect(steps).toBeGreaterThan(0)
})

test("only penguins that are built over move, and the others keep their number", () => {
  const { walls, walkers } = field()
  walkers.settle(10)
  const before = [...walkers.all]
  const built = [before[2]!, before[6]!]
  for (const { toX, toZ } of built) walls.add(`${toX},${toZ}`)
  walkers.settle(10)
  expect(walkers.all).toHaveLength(10)
  for (const { toX, toZ } of walkers.all) expect(walls.has(`${toX},${toZ}`)).toBe(false)
  for (const [i, walker] of before.entries()) expect(walkers.all[i] === walker).toBe(!built.includes(walker))
})

test("as many penguins come as there is room for", () => {
  const everywhere = Array.from({ length: SIZE * SIZE }, (_, i) => `${i % SIZE},${Math.floor(i / SIZE)}`)
  const { walls, walkers } = field(...everywhere.slice(2))
  walkers.settle(8)
  expect(walkers.all).toHaveLength(2)
  for (const tile of everywhere) walls.add(tile)
  walkers.settle(8)
  expect(walkers.all).toHaveLength(0)
})

test("a long wait, as in a hidden tab, moves each penguin one step at most", () => {
  const { walkers } = field()
  walkers.settle(5)
  for (let i = 0; i < 20; i++) {
    const before = walkers.all.map(({ toX, toZ }) => ({ toX, toZ }))
    walkers.advance(3600)
    for (const [k, { toX, toZ, progress }] of walkers.all.entries()) {
      expect(Math.abs(toX - before[k]!.toX) + Math.abs(toZ - before[k]!.toZ)).toBeLessThanOrEqual(1)
      expect(progress).toBeLessThan(1)
    }
  }
})
