import { expect, test } from "vitest"
import { refund, START_COINS, summarize, upgradeCost } from "../../src/sim/economy"
import { Island } from "../../src/sim/state"

// Expected numbers are worked out by hand from the plan's formulas, not from the code.

const spot = (x: number) => ({ x, z: 0, rotation: 0 }) as const

test("an empty island is neutral", () => {
  expect(summarize([])).toEqual({ fun: 0, crowding: 0, happiness: 50, multiplier: 1, incomePerMinute: 0 })
})

test("income, fun and crowding add up", () => {
  // Coffee Shop 30/2/4 and Gift Shop 140/0/12: good 12, bad 26, happiness 12/38.
  const summary = summarize([
    { type: "coffeeShop", level: 1 },
    { type: "giftShop", level: 1 },
  ])
  expect(summary.happiness).toBeCloseTo(31.5789, 3)
  expect(summary.incomePerMinute).toBeCloseTo(170 * 0.815789, 3)
})

test("upgrades raise income and fun but not crowding", () => {
  // Level 3 Night Club: income 260 x 3.5 = 910, fun 35, crowding 20: happiness 45/75.
  expect(summarize([{ type: "nightClub", level: 3 }])).toEqual({
    fun: 35,
    crowding: 20,
    happiness: 60,
    multiplier: 1.1,
    incomePerMinute: expect.closeTo(1001, 6),
  })
})

test("upgrade prices and refunds", () => {
  expect(upgradeCost({ type: "coffeeShop", level: 1 })).toBe(225)
  expect(upgradeCost({ type: "coffeeShop", level: 2 })).toBe(450)
  expect(upgradeCost({ type: "coffeeShop", level: 3 })).toBeUndefined()
  expect(upgradeCost({ type: "bench", level: 1 })).toBeUndefined()
  expect(refund({ type: "coffeeShop", level: 1 })).toBe(150)
  expect(refund({ type: "coffeeShop", level: 2 })).toBe(375)
  expect(refund({ type: "coffeeShop", level: 3 })).toBe(825)
})

test("building, upgrading and selling always gives every coin back", () => {
  const island = new Island()
  island.place("coffeeShop", spot(0))
  const { id } = island.objectAt(0, 0)!
  expect(island.coins).toBe(350)
  expect(island.upgrade(id)).toBe(true)
  expect(island.coins).toBe(125)
  expect(island.upgrade(id)).toBe(false) // 450 is too much
  expect(island.get(id)?.level).toBe(2)
  island.sell(id)
  expect(island.coins).toBe(START_COINS)
})

test("refuses what it can't pay for", () => {
  const island = new Island()
  expect(island.place("iceRink", spot(0))).toBe(false)
  expect(island.coins).toBe(START_COINS)
  expect([...island.objects]).toEqual([])
})

test("earns by elapsed time, however it is divided up", () => {
  const steady = new Island()
  const jumpy = new Island()
  for (const island of [steady, jumpy]) island.place("coffeeShop", spot(0))
  for (let i = 0; i < 600; i++) steady.advance(0.1)
  jumpy.advance(60)
  // One minute: 30 x (0.5 + 12/26) = 28.846
  expect(jumpy.coins).toBeCloseTo(350 + 28.846, 3)
  expect(steady.coins).toBeCloseTo(jumpy.coins, 6)
})
