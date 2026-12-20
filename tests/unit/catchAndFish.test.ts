import { describe, expect, test } from "vitest"
import type { Key } from "../../src/sim/arcade"
import { bagsIn, CoffeeCatch, LEVELS, MOST_BAGS } from "../../src/sim/coffeeCatch"
import { CRAB_DEPTH, FishingHole, HEIGHT, SCHOOL, SURFACE } from "../../src/sim/fishingHole"

/** The time between two pictures, in seconds. */
const STEP = 1 / 60
const NOTHING: ReadonlySet<Key> = new Set()
const LEFT: ReadonlySet<Key> = new Set(["left"])
const RIGHT: ReadonlySet<Key> = new Set(["right"])

function wait(game: CoffeeCatch | FishingHole, seconds: number, held = NOTHING) {
  for (let i = 0; i < seconds / STEP; i++) game.advance(STEP, held)
}
/** Lets time pass until something is true, for at most a few minutes of the game. */
function waitUntil(game: CoffeeCatch | FishingHole, isDone: () => boolean, held = NOTHING) {
  for (let i = 0; !isDone() && i < 300 / STEP; i++) game.advance(STEP, held)
  expect(isDone()).toBe(true)
}

// Random numbers that are always the same. With 0.5 in Coffee Catch, each bag lands where the penguin starts. With 0
// in Fishing Hole, only fish come, from the left and at the same depth, 30. With 0.7, only jellyfish come, from the
// right and at a depth of about 68.
const middle = () => 0.5
const fish = () => 0
const jellyfish = () => 0.7

describe("Coffee Catch", () => {
  test("caught bags are carried, slow the penguin down, and score on the platform", () => {
    const game = new CoffeeCatch(middle)
    const start = game.x
    waitUntil(game, () => game.carried === 3)
    wait(game, 0.5, LEFT)
    const slowWalk = start - game.x
    waitUntil(game, () => game.carried === 0, LEFT)
    expect(game.score).toBe(30)
    const from = game.x
    wait(game, 0.5, RIGHT)
    expect(game.x - from).toBeGreaterThan(slowWalk * 1.2)
  })

  test(`more than ${MOST_BAGS} bags at once cost a life and the bags`, () => {
    const game = new CoffeeCatch(middle)
    waitUntil(game, () => game.carried === MOST_BAGS)
    waitUntil(game, () => game.lives === 2)
    expect(game.carried).toBe(0)
  })

  test("bags that aren't caught are lost, and the next truck comes once one is empty", () => {
    const game = new CoffeeCatch(() => 0) // everything lands near the platform
    wait(game, 2, RIGHT)
    waitUntil(game, () => game.level === 2, RIGHT)
    expect(game.score).toBe(0)
    expect(game.lives).toBe(3)
    expect(game.bagsLeft).toBe(bagsIn(2))
  })

  test("from the second truck on, other things come as well, and they cost a life", () => {
    const game = new CoffeeCatch(() => 0)
    waitUntil(game, () => game.flights.length > 0, RIGHT)
    expect(game.flights[0]!.kind).toBe("bag") // nothing else on the first truck
    waitUntil(game, () => game.level === 2, RIGHT)
    waitUntil(game, () => game.flights.length > 0, LEFT)
    expect(game.flights[0]!.kind).toBe("anvil")
    waitUntil(game, () => game.lives === 2, LEFT)
  })

  test(`after ${LEVELS} trucks the game is won`, () => {
    const game = new CoffeeCatch(() => 0.99) // only bags, which land near the truck
    waitUntil(game, () => game.isOver, LEFT)
    expect(game.hasWon).toBe(true)
    expect(game.lives).toBe(3)
    expect(game.level).toBe(LEVELS)
  })
})

describe("Fishing Hole", () => {
  test("a fish bites the worm, and counts once it is pulled out", () => {
    const game = new FishingHole(fish)
    game.aim(30)
    waitUntil(game, () => game.hasFish)
    game.aim(SURFACE)
    waitUntil(game, () => game.caught === 1)
    expect(game.score).toBe(10)
    expect(game.hasFish).toBe(false)
  })

  test("the keys move the hook, and take over from pointing", () => {
    const game = new FishingHole(fish)
    game.aim(HEIGHT)
    wait(game, 0.5)
    game.press("up")
    const depth = game.hook.y
    wait(game, 0.25, new Set<Key>(["up"]))
    expect(game.hook.y).toBeCloseTo(depth - 10, 0)
    wait(game, 0.25)
    expect(game.hook.y).toBeCloseTo(depth - 10, 0) // it no longer goes to where it was pointed
  })

  test("a jellyfish takes the worm, and a new one goes on at the surface", () => {
    const game = new FishingHole(jellyfish)
    game.aim(67.8)
    waitUntil(game, () => !game.isBaited)
    expect(game.worms).toBe(2)
    wait(game, 5) // it isn't taken again without a worm
    expect(game.worms).toBe(2)
    game.aim(SURFACE)
    waitUntil(game, () => game.isBaited)
  })

  test("the crab at the bottom cuts the line, and without worms the game is over", () => {
    const game = new FishingHole(fish)
    for (const worms of [2, 1, 0]) {
      game.aim(CRAB_DEPTH + 2)
      waitUntil(game, () => game.worms === worms)
      game.aim(SURFACE)
      wait(game, 3)
    }
    expect(game.isOver).toBe(true)
  })

  test("a tin of worms gives another worm", () => {
    const game = new FishingHole(() => 0.97)
    game.aim(82.4)
    waitUntil(game, () => game.worms === 4)
    expect(game.worms).toBe(4) // once for each tin
  })

  test(`after ${SCHOOL} fish the big fish comes, and swims past a hook without a fish`, () => {
    const game = new FishingHole(fish)
    waitUntil(game, () => game.visitors.some(({ kind }) => kind === "bigFish"))
    expect(game.level).toBeGreaterThan(4)
    waitUntil(game, () => game.isOver)
    expect(game.hasWon).toBe(false)
  })

  test("with a fish on the hook, the big fish bites and the game is won", () => {
    const game = new FishingHole(fish)
    waitUntil(game, () => game.visitors.some(({ kind }) => kind === "bigFish"))
    game.aim(30)
    waitUntil(game, () => game.isOver)
    expect(game.hasWon).toBe(true)
    expect(game.score).toBeGreaterThanOrEqual(200)
  })
})
