import { describe, expect, test } from "vitest"
import type { Key } from "../../src/sim/arcade"
import { bagsFor, CoffeeCatch, LEVELS, MOST_BAGS, TRUCK_EDGE } from "../../src/sim/coffeeCatch"
import { FISH_FOR, FishingHole, HEIGHT, SURFACE, type Swimmer, WIDTH } from "../../src/sim/fishingHole"

/** The time between two pictures, in seconds. */
const STEP = 1 / 60
const NOTHING: ReadonlySet<Key> = new Set()

function wait(game: CoffeeCatch | FishingHole, seconds: number) {
  for (let i = 0; i < seconds / STEP; i++) game.advance(STEP, NOTHING)
}
/** Lets time pass until something is true, for at most a few minutes of the game. */
function waitUntil(game: CoffeeCatch | FishingHole, isDone: () => boolean) {
  for (let i = 0; !isDone() && i < 300 / STEP; i++) game.advance(STEP, NOTHING)
  expect(isDone()).toBe(true)
}

/** Keeps the hook at the depth of the first of a kind until something is true, for things that sink. */
function follow(game: FishingHole, kind: Swimmer, isDone: () => boolean) {
  for (let i = 0; !isDone() && i < 300 / STEP; i++) {
    const it = game.visitors.find((visitor) => visitor.kind === kind)
    if (it) game.aim(it.y)
    game.advance(STEP, NOTHING)
  }
  expect(isDone()).toBe(true)
}

describe("Coffee Catch", () => {
  // The games below get the same "random" number every time, which decides what comes and where it lands. With
  // BAGS only bags come, landing where the penguin starts. ANVILS, FISH and POTS bring only that, once it may come.
  const BAGS = 0.48
  const BAGS_LAND = 49.76
  const ANVILS = 0.7
  const FISH = 0.8
  const POTS = 0.9
  const LIVES = 0.55
  const LIVES_LAND = 54.1

  /** Catches bags and drops them off until the truck is empty. Only bags may come. */
  function emptyTruck(game: CoffeeCatch) {
    const { level } = game
    while (game.level === level && !game.hasWon) {
      game.aim(BAGS_LAND)
      waitUntil(game, () => game.carried === MOST_BAGS - 1)
      game.aim(0)
      waitUntil(game, () => game.isAtPlatform)
      while (game.carried > 0 && game.level === level && !game.hasWon) game.dropOff()
    }
  }

  test("bags score when caught, and again when dropped off one at a time at the platform", () => {
    const game = new CoffeeCatch(() => BAGS)
    waitUntil(game, () => game.carried === 2)
    expect(game.score).toBe(2 * 2)
    game.press("fire") // too far from the platform
    expect(game.carried).toBe(2)
    game.aim(0)
    waitUntil(game, () => game.isAtPlatform)
    game.press("fire")
    expect([game.carried, game.delivered, game.score]).toEqual([1, 1, 2 * 2 + 3])
    game.dropOff()
    expect([game.carried, game.delivered, game.score]).toEqual([0, 2, 2 * 2 + 2 * 3])
  })

  test("the arrow keys take over from pointing", () => {
    const game = new CoffeeCatch(() => BAGS)
    game.aim(0)
    game.press("right")
    wait(game, 0.5)
    expect(game.x).toBeCloseTo(50, 5)
    game.advance(0.5, new Set(["right"]))
    expect(game.x).toBeCloseTo(50 + 35, 5)
  })

  test(`catching bag number ${MOST_BAGS + 1} costs a life and every bag`, () => {
    const game = new CoffeeCatch(() => BAGS)
    waitUntil(game, () => game.carried === MOST_BAGS)
    expect(game.lives).toBe(3)
    waitUntil(game, () => game.lives === 2)
    expect(game.carried).toBe(0)
  })

  test("only bags that are dropped off empty the truck, and then the next one comes", () => {
    let random = BAGS
    const game = new CoffeeCatch(() => random)
    game.aim(0)
    wait(game, 20) // every bag falls to the floor
    expect([game.level, game.delivered, game.score]).toEqual([1, 0, 0])
    emptyTruck(game)
    expect([game.level, game.delivered, game.lives]).toEqual([2, 0, 3])
    expect(game.flights).toHaveLength(0) // the air is cleared for the next truck
    expect(game.score).toBe(bagsFor(1) * (2 + 3))
  })

  test("more comes at once on later trucks", () => {
    const game = new CoffeeCatch(() => BAGS)
    for (const [i, atOnce] of [1, 2, 2, 3, 4].entries()) {
      while (game.level < i + 1) emptyTruck(game)
      game.aim(TRUCK_EDGE) // out of the way, so that every bag falls
      let most = 0
      for (let frame = 0; frame < 10 / STEP; frame++) {
        game.advance(STEP, NOTHING)
        most = Math.max(most, game.flights.length)
      }
      expect(most, `truck ${i + 1}`).toBe(atOnce)
    }
  })

  test.each([
    [2, "anvil", ANVILS, 74],
    [3, "fish", FISH, 24],
    [4, "flower pot", POTS, 50],
  ])(
    "from truck %i, one %s at a time comes, always to the same place, and it costs a life and every bag",
    (level, _, kind, to) => {
      let random = BAGS
      const game = new CoffeeCatch(() => random)
      while (game.level < level - 1) emptyTruck(game)
      random = kind
      wait(game, 10)
      expect(game.flights).toHaveLength(0) // not on the truck before
      random = BAGS
      emptyTruck(game)
      game.aim(to - 20)
      random = kind
      wait(game, 6)
      expect(game.lives).toBe(3) // it fell beside the penguin
      random = BAGS
      waitUntil(game, () => game.flights.every((flight) => flight.kind === "bag"))
      game.aim(BAGS_LAND)
      waitUntil(game, () => game.carried === 2)
      random = kind
      game.aim(to)
      for (let i = 0; game.lives === 3 && i < 600; i++) {
        game.advance(STEP, NOTHING)
        expect(game.flights.filter((flight) => flight.kind !== "bag")).toSatisfy(
          (flights: unknown[]) => flights.length <= 1,
        )
      }
      expect(game.lives).toBe(2)
      expect(game.carried).toBe(0)
      wait(game, 1)
      expect(game.flights).toHaveLength(0) // the air is cleared, for a moment's rest
    },
  )

  test("on the third and fifth trucks, one extra life comes", () => {
    let random = BAGS
    const game = new CoffeeCatch(() => random)
    for (const [level, lives] of [
      [1, 3],
      [2, 3],
      [3, 4],
      [4, 4],
      [5, 5],
    ]) {
      while (game.level < level!) emptyTruck(game)
      random = LIVES
      game.aim(LIVES_LAND)
      wait(game, 20)
      expect(game.lives, `truck ${level}`).toBe(lives)
      random = BAGS
    }
  })

  test(`after ${LEVELS} trucks the game is won`, () => {
    const game = new CoffeeCatch(() => BAGS)
    while (!game.hasWon) emptyTruck(game)
    expect([game.isOver, game.lives, game.level]).toEqual([true, 3, LEVELS])
    // Each bag scores twice the level when caught, and three times when dropped off, perhaps on the next level.
    const most = [1, 2, 3, 4, 5].reduce((sum, level) => sum + bagsFor(level) * level * (2 + 3), 0)
    expect(game.score).toBeGreaterThan(most - 5 * 2 * LEVELS)
    expect(game.score).toBeLessThanOrEqual(most)
  })
})

describe("Fishing Hole", () => {
  // As above. With FISH only fish come, at a depth of 31. BARRELS, BOOTS and WORMS bring only those, which sink.
  // JELLYFISH (after the fifth fish) swim at 85, and SHARKS (after fish 19) at about 91.
  const FISH = 0
  const FISH_DEPTH = 31
  const BARRELS = 0.6
  const BOOTS = 0.75
  const WORMS = 0.9
  const JELLYFISH = 0.857
  const SHARKS = 0.95
  const BIG_FISH = 0.999

  /** Catches fish and pulls them out, keeping out of the crab's way. Only fish may come. */
  function catchFish(game: FishingHole, count: number) {
    const goal = game.caught + count
    for (let i = 0; game.caught < goal && i < 600 / STEP; i++) {
      const isSafe = game.isBaited && !game.hasFish && game.crab === undefined
      game.aim(isSafe ? FISH_DEPTH : SURFACE)
      game.advance(STEP, NOTHING)
    }
    expect(game.caught).toBe(goal)
  }

  test("a fish bites the worm, others swim past while it is on the hook, and it counts once out of the water", () => {
    const game = new FishingHole(() => FISH)
    game.aim(FISH_DEPTH)
    waitUntil(game, () => game.hasFish)
    wait(game, 10)
    expect([game.hasFish, game.caught]).toEqual([true, 0])
    game.aim(SURFACE)
    waitUntil(game, () => game.caught === 1)
    expect(game.score).toBe(4)
  })

  test("the keys move the hook, and take over from pointing", () => {
    const game = new FishingHole(() => FISH)
    game.aim(HEIGHT)
    wait(game, 0.5)
    game.press("up")
    const depth = game.hook.y
    game.advance(0.25, new Set(["up"]))
    expect(game.hook.y).toBeCloseTo(depth - 11.25, 5)
    game.advance(0.25, new Set(["down"]))
    expect(game.hook.y).toBeCloseTo(depth, 5)
    wait(game, 1)
    expect(game.hook.y).toBeCloseTo(depth, 5) // no longer where it was pointed
  })

  test.each([
    ["barrel", BARRELS],
    ["boot", BOOTS],
  ] satisfies [Swimmer, number][])("a %s knocks the fish off the hook, but leaves the worm", (name, kind) => {
    let random = FISH
    const game = new FishingHole(() => random)
    game.aim(FISH_DEPTH)
    waitUntil(game, () => game.hasFish)
    random = kind
    follow(game, name, () => !game.hasFish)
    expect([game.worms, game.isBaited, game.caught]).toEqual([3, true, 0])
  })

  test("barrels drop into the water beside the hole, and reach the line at different depths", () => {
    const depths = [0.58, 0.71].map((random) => {
      const game = new FishingHole(() => random) // only barrels, dropped further away with a larger number
      game.aim(SURFACE)
      let highest = HEIGHT
      let depth = 0
      for (let i = 0; depth === 0 && i < 20 / STEP; i++) {
        game.advance(STEP, NOTHING)
        const barrel = game.visitors.find(({ kind }) => kind === "barrel")
        highest = Math.min(highest, (barrel?.y ?? HEIGHT) - (barrel?.height ?? 0) / 2)
        if (barrel && Math.abs(barrel.x - WIDTH / 2) < 0.5) depth = barrel.y
      }
      expect(highest).toBeGreaterThanOrEqual(SURFACE) // never on the ice
      return depth
    })
    expect(depths[0]).toBeGreaterThan(SURFACE)
    expect(depths[1]! - depths[0]!).toBeGreaterThan(5)
  })

  test("a tin of worms gives one worm", () => {
    const game = new FishingHole(() => WORMS)
    follow(game, "worms", () => game.worms === 4)
    game.advance(STEP, NOTHING)
    expect(game.worms).toBe(4) // the tin is taken
  })

  test(`after ${FISH_FOR.jellyfish} fish, jellyfish come: they shock the whole line and take the worm`, () => {
    let random = JELLYFISH
    const game = new FishingHole(() => random)
    game.aim(HEIGHT)
    wait(game, 20)
    expect(game.worms).toBe(3) // no jellyfish yet
    random = FISH
    catchFish(game, FISH_FOR.jellyfish)
    random = JELLYFISH
    game.aim(60) // above them
    wait(game, 10)
    expect(game.worms).toBe(3)
    game.aim(HEIGHT) // the hook is below them, the line through them
    waitUntil(game, () => game.worms === 2)
    expect(game.isBaited).toBe(false)
    random = FISH
    game.aim(FISH_DEPTH) // a fish doesn't bite a bare hook
    wait(game, 10)
    expect(game.hasFish).toBe(false)
    game.aim(SURFACE)
    waitUntil(game, () => game.isBaited)
  })

  test("without worms the game is over", () => {
    let random = FISH
    const game = new FishingHole(() => random)
    catchFish(game, FISH_FOR.jellyfish)
    random = JELLYFISH
    for (const worms of [2, 1, 0]) {
      game.aim(HEIGHT)
      waitUntil(game, () => game.worms === worms)
      game.aim(SURFACE)
      waitUntil(game, () => game.isBaited || game.isOver)
    }
    expect(game.isOver).toBe(true)
  })

  test(`after ${FISH_FOR.shark} fish, sharks come and bite off the worm and the fish`, () => {
    let random = FISH
    const game = new FishingHole(() => random)
    catchFish(game, FISH_FOR.shark - 1)
    random = SHARKS
    wait(game, 20)
    expect(game.visitors.some(({ kind }) => kind === "shark")).toBe(false)
    random = FISH
    catchFish(game, 1)
    game.aim(FISH_DEPTH)
    waitUntil(game, () => game.hasFish)
    random = SHARKS
    game.aim(91)
    waitUntil(game, () => game.worms === 2)
    expect(game.hasFish).toBe(false)
    const kinds = game.visitors.map(({ kind }) => kind)
    expect(kinds).toContain("shark")
    expect(kinds).not.toContain("jellyfish") // which would take the worm too
  })

  test(`after ${FISH_FOR.crab} fish, the crab comes under the ice and cuts the line unless the hook is out`, () => {
    const game = new FishingHole(() => FISH)
    catchFish(game, FISH_FOR.crab)
    game.aim(FISH_DEPTH + 10)
    waitUntil(game, () => (game.crab?.waited ?? 0) > 0) // by the hole
    wait(game, 1.5)
    expect(game.worms).toBe(3) // it waits a moment first
    waitUntil(game, () => game.worms === 2)
    game.aim(SURFACE)
    waitUntil(game, () => game.crab === undefined)
    waitUntil(game, () => game.crab !== undefined)
    waitUntil(game, () => game.crab === undefined)
    expect(game.worms).toBe(2)
  })

  test(`after ${FISH_FOR.bigFish} fish the big fish comes and stays, and only a fish on the hook catches it`, () => {
    let random = FISH
    const game = new FishingHole(() => random)
    catchFish(game, FISH_FOR.bigFish)
    expect(game.level).toBe(5)
    random = BIG_FISH // it swims at about 94
    waitUntil(game, () => game.visitors.some(({ kind }) => kind === "bigFish"))
    random = FISH
    game.aim(94)
    wait(game, 40) // it passes the worm, both ways
    expect(game.visitors.some(({ kind }) => kind === "bigFish")).toBe(true)
    expect(game.isOver).toBe(false)
    for (let i = 0; !game.isOver && i < 300 / STEP; i++) {
      const isBaited = game.isBaited && game.crab === undefined
      game.aim(game.hasFish ? 94 : isBaited ? FISH_DEPTH : SURFACE) // out of the crab's way between tries
      game.advance(STEP, NOTHING)
    }
    expect(game.hasWon).toBe(true)
    expect(game.score).toBe(FISH_FOR.bigFish * 4 + 100)
  })
})
