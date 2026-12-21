import { describe, expect, test } from "vitest"
import { type Key, touches } from "../../src/sim/arcade"
import {
  BAG_THROWS,
  bagsFor,
  CoffeeCatch,
  DAZED,
  type Flight,
  FLOOR,
  HAZARDS,
  LEVELS,
  LIFE,
  LYING,
  lyingFor,
  MOST_BAGS,
  placeOf,
  PLATFORM_EDGE,
  THROWS,
  TRUCK_EDGE,
} from "../../src/sim/coffeeCatch"
import {
  FISH_FOR,
  FishingHole,
  HOOK_RANGE,
  HOOKED_FISH,
  SHARK_REACH,
  SURFACE,
  type Swimmer,
  type Visitor,
  WARNED_AT,
  WIDTH,
} from "../../src/sim/fishingHole"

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
/** "Random" numbers that go round and round these. */
function cycle(...values: number[]) {
  let i = 0
  return () => values[i++ % values.length]!
}

/** The "random" number that always picks the throw in this place, in Coffee Catch. */
const pick = (place: number) => (place + 0.5) / THROWS
/** Whether something thrown in Coffee Catch has been missed, or caught and so gone. */
const isGone = (game: CoffeeCatch, flight: Flight) => flight.isMissed || !game.flights.includes(flight)

/** Drops off every bag carried in Coffee Catch. Only for a truck just begun, so that it isn't emptied. */
function dropAll(game: CoffeeCatch) {
  game.aim(0)
  while (game.carried > 0) game.dropOff()
}
/** Gone off the side of the screen, in Fishing Hole. */
const isOffScreen = ({ x }: Visitor) => Math.abs(x - WIDTH / 2) > WIDTH / 2

describe("Coffee Catch", () => {
  // The games below mostly get the same "random" number every time, which decides what is thrown, and the pause
  // before the next throw. Each picks one of the throws, which are the bag throws, the life, and the hazards in turn.
  // When the life or a hazard may not come, a bag comes instead: the first bag throw for the life, and the second,
  // third and fourth for the anvil, the fish and the pot.
  const BAGS = pick(BAG_THROWS.length - 1) // the shortest throw
  const BAGS_LAND = BAG_THROWS.at(-1)!.to
  const LONGEST = pick(0) // the longest throw, with short pauses between
  const LIVES = pick(BAG_THROWS.length)
  /** The number that picks the hazard in this place. */
  const hazard = (place: number) => pick(BAG_THROWS.length + 1 + place)
  const [FISH, POTS] = [hazard(1), hazard(2)]

  /** Catches bags and drops them off until the truck is empty. Only bags may come. */
  /** Catches bags and drops them off until the truck is empty, and returns how many were dropped off. */
  function emptyTruck(game: CoffeeCatch) {
    const { level } = game
    let drops = 0
    while (game.level === level && !game.hasWon) {
      game.aim(BAGS_LAND)
      waitUntil(game, () => game.carried === MOST_BAGS - 1)
      game.aim(0)
      for (; game.carried > 0 && game.level === level && !game.hasWon; drops++) game.dropOff()
    }
    return drops
  }

  test("the penguin goes where it is pointed at once, between the platform and the truck", () => {
    const game = new CoffeeCatch(() => BAGS)
    game.aim(50)
    expect(game.x).toBe(50)
    game.aim(0)
    expect(game.x).toBe(PLATFORM_EDGE)
    expect(game.isAtPlatform).toBe(true)
    game.aim(100)
    expect(game.x).toBe(TRUCK_EDGE)
    game.advance(0.5, new Set(["left"]))
    expect(game.x).toBeCloseTo(TRUCK_EDGE - 30, 5)
  })

  test.each(BAG_THROWS.map((bag, i) => [i + 1, bag.to, bag.duration, i] as const))(
    "bag throw %i always comes down at %d across, after %d seconds",
    (_, to, duration, place) => {
      const game = new CoffeeCatch(() => pick(place))
      waitUntil(game, () => game.flights.length > 0)
      expect(game.flights[0]).toMatchObject({ kind: "bag", to, duration })
    },
  )

  test("bags score when caught, and again when dropped off one at a time at the platform", () => {
    const game = new CoffeeCatch(() => BAGS)
    game.aim(BAGS_LAND)
    waitUntil(game, () => game.carried === 2)
    expect(game.score).toBe(2 * 2)
    game.press("fire") // too far from the platform
    expect(game.carried).toBe(2)
    game.aim(0)
    game.press("fire")
    expect([game.carried, game.delivered, game.score]).toEqual([1, 1, 2 * 2 + 2]) // one more than the truck's number
    game.dropOff()
    expect([game.carried, game.delivered, game.score]).toEqual([0, 2, 2 * 2 + 2 * 2])
  })

  test("a missed bag costs two points, but the score never goes below nothing", () => {
    const game = new CoffeeCatch(() => BAGS)
    game.aim(BAGS_LAND)
    waitUntil(game, () => game.carried === 2)
    game.aim(0)
    waitUntil(game, () => game.flights.some(({ isMissed }) => isMissed))
    expect(game.score).toBe(2 * 2 - 2)
    wait(game, 20)
    expect(game.score).toBe(0)
  })

  test.each([
    [11.5, "caught", 1],
    [12.5, "missed", 0],
  ])("a bag %d away from the penguin is %s", (away, _, carried) => {
    const game = new CoffeeCatch(() => BAGS)
    game.aim(BAGS_LAND - away)
    waitUntil(game, () => game.flights.length > 0)
    const bag = game.flights[0]!
    waitUntil(game, () => isGone(game, bag))
    expect(game.carried).toBe(carried)
  })

  test("a bag that is missed falls to the floor, lies there a moment, and goes", () => {
    const game = new CoffeeCatch(() => BAGS)
    game.aim(0)
    waitUntil(game, () => game.flights[0]?.isMissed === true)
    const bag = game.flights[0]!
    let above = placeOf(bag).y
    for (let i = 0; lyingFor(bag) === undefined && i < 10 / STEP; i++) {
      above = placeOf(bag).y
      game.advance(STEP, NOTHING)
    }
    expect([above < FLOOR, placeOf(bag).y]).toEqual([true, FLOOR]) // it reached the floor just now
    wait(game, LYING - 0.1)
    expect(game.flights).toContain(bag)
    wait(game, 0.2)
    expect(game.flights).not.toContain(bag)
  })

  test(`catching bag number ${MOST_BAGS + 1} flattens the penguin for ${DAZED} seconds, and costs a life and every bag`, () => {
    const game = new CoffeeCatch(() => LONGEST)
    const { to } = BAG_THROWS[0]!
    game.aim(to)
    waitUntil(game, () => game.carried === MOST_BAGS)
    waitUntil(game, () => game.lives === 2)
    expect([game.carried, game.hitBy, game.dazed]).toEqual([0, "bag", DAZED])
    const before = new Set(game.flights)
    const inTheAir = game.flights.filter(({ isMissed }) => !isMissed)
    expect(inTheAir.length).toBeGreaterThan(0)
    const { score } = game
    game.aim(30)
    expect(game.x).toBe(to) // flattened
    // What was in the air falls past, costing nothing, and nothing new is thrown.
    for (game.advance(STEP, NOTHING); game.dazed > 0; game.advance(STEP, NOTHING))
      expect(game.flights.every((flight) => before.has(flight))).toBe(true)
    expect(inTheAir.every((flight) => isGone(game, flight))).toBe(true)
    expect([game.carried, game.score]).toEqual([0, score])
    expect(game.flights.some((flight) => !before.has(flight))).toBe(true) // a throw as soon as it is up
    game.aim(30)
    expect(game.x).toBe(30)
  })

  test("losing the last life ends the game once the penguin is up, with nothing more thrown, and then nothing moves", () => {
    const game = new CoffeeCatch(() => BAGS)
    game.aim(BAGS_LAND)
    waitUntil(game, () => game.lives === 0)
    expect(game.isOver).toBe(false) // the last flattening plays out first
    const before = new Set(game.flights)
    for (game.advance(STEP, NOTHING); game.dazed > 0; game.advance(STEP, NOTHING)) expect(game.isOver).toBe(false)
    expect(game.isOver).toBe(true)
    expect(game.flights.every((flight) => before.has(flight))).toBe(true) // not even on the last moment
    const frozen = JSON.stringify(game.flights)
    game.advance(1, new Set(["left"]))
    game.aim(30)
    expect([JSON.stringify(game.flights), game.x]).toEqual([frozen, BAGS_LAND])
  })

  test(`only bags dropped off empty the truck, ${bagsFor(1)} on the first, and what was in the air goes with it`, () => {
    const game = new CoffeeCatch(() => pick(1)) // thrown far from the platform, and often in the air while one falls
    const { to } = BAG_THROWS[1]!
    game.aim(0)
    wait(game, 20) // every bag falls to the floor
    expect([game.level, game.delivered, game.score]).toEqual([1, 0, 0])
    let drops = 0
    let beforeLast = 0
    let missed: Flight[] = []
    let inTheAir: Flight[] = []
    let falling: Flight[] = []
    while (game.level === 1) {
      game.aim(to)
      waitUntil(game, () => game.carried > 0)
      game.aim(0)
      // One missed and still falling to the floor, and another in the air.
      waitUntil(
        game,
        () =>
          game.flights.some((flight) => flight.isMissed && lyingFor(flight) === undefined) &&
          game.flights.some(({ isMissed }) => !isMissed),
      )
      while (game.carried > 0 && game.level === 1) {
        missed = game.flights.filter(({ isMissed }) => isMissed)
        inTheAir = game.flights.filter(({ isMissed }) => !isMissed)
        falling = missed.filter((flight) => lyingFor(flight) === undefined)
        beforeLast = game.delivered
        game.dropOff()
        drops++
      }
    }
    expect([drops, beforeLast, game.level]).toEqual([bagsFor(1), bagsFor(1) - 1, 2])
    expect([inTheAir.length > 0, falling.length > 0]).toEqual([true, true])
    expect(game.flights).toEqual(missed) // what was missed stays, still falling or lying there
    expect(game.changing).toBeGreaterThan(0)
    while (game.changing > 0) {
      expect(game.flights.every((flight) => missed.includes(flight))).toBe(true)
      game.advance(STEP, NOTHING)
    }
    expect(game.flights.some((flight) => missed.includes(flight))).toBe(false) // they faded meanwhile
    game.aim(to)
    waitUntil(game, () => game.carried > 0)
    game.aim(0)
    const { score } = game
    game.dropOff()
    expect(game.score).toBe(score + 3) // one more than the truck's number
  })

  test(`more comes at once on later trucks, and emptying truck ${LEVELS} wins the game`, () => {
    let random = BAGS
    const game = new CoffeeCatch(() => random)
    const drops: number[] = [] // to empty each truck
    for (const [i, atOnce] of [2, 2, 3, 3, 4].entries()) {
      random = BAGS
      if (i > 0) drops.push(emptyTruck(game))
      // The longest throw, with the shortest pauses: truck 1's are already long enough to keep it to two, and on the
      // others only the limit holds them back.
      random = 0
      game.aim(100) // out of the way, so that every bag falls
      let most = 0
      for (let frame = 0; frame < 15 / STEP; frame++) {
        game.advance(STEP, NOTHING)
        most = Math.max(most, game.flights.filter(({ isMissed }) => !isMissed).length)
      }
      expect(most, `truck ${i + 1}`).toBe(atOnce)
    }
    random = BAGS
    drops.push(emptyTruck(game))
    expect(drops).toEqual([1, 2, 3, 4, 5].map((truck) => 15 + 10 * truck))
    expect([game.hasWon, game.isOver, game.lives, game.level]).toEqual([true, true, 3, LEVELS])
  })

  // Each stands where neither that thing nor the bags that come instead reach it, and watches that only one comes at
  // a time. The anvil falls quicker than its own number's pauses, so it gets the shortest pauses between; the others'
  // own numbers already leave time for a second to come if it could. Then each stands just out of reach, where it
  // misses, and just within, where it hits.
  const PLACES: Record<string, { safe: number; side: number; pause: number }> = {
    anvil: { safe: 57.5, side: -1, pause: 0 },
    fish: { safe: TRUCK_EDGE, side: 1, pause: FISH },
    pot: { safe: PLATFORM_EDGE, side: 1, pause: POTS },
  }
  test.each(HAZARDS.map((thing, i) => ({ ...thing, roll: hazard(i), ...PLACES[thing.kind]! })))(
    "one $kind at a time comes from truck $from on, and hits up to $reach away",
    ({ kind, from, to, reach, roll, safe, side, pause }) => {
      let random = cycle(BAGS)
      const game = new CoffeeCatch(() => random())
      const isOut = () => game.flights.some((flight) => flight.kind === kind && !flight.isMissed)
      while (game.level < from - 1) emptyTruck(game)
      game.aim(safe)
      random = cycle(roll)
      wait(game, 10)
      expect(
        game.flights.some((flight) => flight.kind === kind),
        "not on the truck before",
      ).toBe(false)
      random = cycle(BAGS)
      emptyTruck(game)
      waitUntil(game, () => game.changing <= 0)
      game.aim(safe)
      random = cycle(pause, roll)
      let isSeen = false
      for (let frame = 0; frame < 5 / STEP; frame++) {
        game.advance(STEP, NOTHING)
        isSeen ||= isOut()
        expect(game.flights.filter((flight) => flight.kind === kind && !flight.isMissed).length).toBeLessThan(2)
      }
      expect([isSeen, game.lives]).toEqual([true, 3])
      random = cycle(BAGS)
      waitUntil(game, () => !isOut())
      dropAll(game)
      game.aim(BAGS_LAND)
      waitUntil(game, () => game.carried > 0) // to lose when hit
      random = cycle(roll)
      game.aim(to + side * (reach + 0.5))
      const thrown = new Set(game.flights)
      waitUntil(game, () =>
        game.flights.some((flight) => flight.kind === kind && flight.isMissed && !thrown.has(flight)),
      )
      expect(game.lives).toBe(3)
      game.aim(to + side * (reach - 0.5))
      waitUntil(game, () => game.lives < 3)
      expect([game.lives, game.carried, game.hitBy]).toEqual([2, 0, kind])
    },
  )

  test.each(HAZARDS.filter(({ elsewhere }) => elsewhere).map((thing) => [thing.kind, thing] as const))(
    "the %s comes down elsewhere half the time, from its truck",
    (_, thing) => {
      const { kind, from, to, elsewhere } = thing
      const roll = hazard(HAZARDS.indexOf(thing))
      let random = cycle(BAGS)
      const game = new CoffeeCatch(() => random())
      const tries = [
        [elsewhere!.from, 0.25, elsewhere!.to],
        [elsewhere!.from, 0.75, to],
      ]
      if (elsewhere!.from > from) tries.unshift([elsewhere!.from - 1, 0.25, to])
      for (const [level, draw, lands] of tries) {
        random = cycle(BAGS)
        while (game.level < level!) emptyTruck(game)
        waitUntil(game, () => game.changing <= 0 && game.dazed <= 0)
        dropAll(game)
        game.aim(59.5) // where neither hits, though bags are caught
        const next = [0.5, roll, draw!] // the pause, the thing, and where it comes down
        random = () => next.shift() ?? BAGS
        waitUntil(game, () => game.flights.some((flight) => flight.kind === kind && !flight.isMissed))
        const flight = game.flights.find((each) => each.kind === kind && !each.isMissed)!
        expect(flight.to, `truck ${level}, ${draw}`).toBe(lands)
        waitUntil(game, () => flight.isMissed)
      }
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
      game.aim(LIFE.to)
      wait(game, 20)
      expect(game.lives, `truck ${level}`).toBe(lives)
      random = BAGS
    }
  })

  test("an extra life that is missed comes again", () => {
    let random = BAGS
    const game = new CoffeeCatch(() => random)
    while (game.level < 3) emptyTruck(game)
    game.aim(TRUCK_EDGE) // out of reach of the life, and of the bags that come instead of it
    random = LIVES
    const lives = new Set<Flight>()
    for (let frame = 0; lives.size < 2 && frame < 30 / STEP; frame++) {
      game.advance(STEP, NOTHING)
      for (const flight of game.flights) if (flight.kind === "life") lives.add(flight)
    }
    expect([lives.size, game.lives]).toEqual([2, 3])
    game.aim(LIFE.to)
    waitUntil(game, () => game.lives === 4)
  })
})

/** Keeps the hook at the depth of one thing, or the first of a kind, until something is true. */
function follow(game: FishingHole, it: Swimmer | Visitor, isDone: () => boolean) {
  for (let i = 0; !isDone() && i < 300 / STEP; i++) {
    const visitor = typeof it === "string" ? game.visitors.find(({ kind }) => kind === it) : it
    if (visitor) game.aim(visitor.y)
    game.advance(STEP, NOTHING)
  }
  expect(isDone()).toBe(true)
}

describe("Fishing Hole", () => {
  // As above. With FISH only fish come, at a depth of 24. BARRELS and BOOTS bring only those, at about 50 and 55.
  // JELLYFISH (from 10 fish) swim about 56, SHARKS (from 22) about 50, and the BIG_FISH (from 60) about 44. Tins of
  // worms come on their own, a minute or more apart.
  const FISH = 0
  const FISH_DEPTH = 24
  const OUT = 15
  const BARRELS = 0.85
  const BOOTS = 0.95
  const JELLYFISH = 0.9
  const SHARKS = 0.95
  const BIG_FISH = 0.999

  /** Catches fish and lands them, keeping out of the crab's way. Only fish may come. */
  function catchFish(game: FishingHole, count: number) {
    const goal = game.caught + count
    for (let i = 0; game.caught < goal && i < 600 / STEP; i++) {
      game.aim(game.isBaited && !game.hasFish && game.crab === undefined ? FISH_DEPTH : OUT)
      if (game.isOutOfWater) game.click()
      game.advance(STEP, NOTHING)
    }
    expect(game.caught).toBe(goal)
  }

  /**
   * Fishes until something is true, with the hook at one depth with just the worm on, and at another with a fish on.
   * Between tries the hook is lifted out of the water, out of the crab's way, for a new worm.
   */
  function fishUntil(game: FishingHole, baited: number, hooked: number, isDone: () => boolean) {
    for (let i = 0; !isDone() && i < 300 / STEP; i++) {
      game.aim(game.hasFish ? hooked : game.isBaited && game.crab === undefined ? baited : OUT)
      if (!game.isBaited && game.isOutOfWater) game.click()
      game.advance(STEP, NOTHING)
    }
    expect(isDone()).toBe(true)
  }

  test("the hook goes where it is pointed at once, from above the ice to the bottom, and the keys move it", () => {
    const game = new FishingHole(() => FISH)
    game.aim(40)
    expect(game.hook.y).toBe(40)
    game.aim(0)
    expect([game.hook.y, game.isOutOfWater]).toEqual([HOOK_RANGE.top, true])
    game.aim(100)
    expect(game.hook.y).toBe(HOOK_RANGE.bottom)
    game.advance(0.25, new Set(["up"]))
    expect(game.hook.y).toBeCloseTo(HOOK_RANGE.bottom - 15, 5)
  })

  test("a fish bites the worm, and is landed by lifting it out of the water and clicking", () => {
    const game = new FishingHole(() => FISH)
    game.aim(OUT)
    game.click() // the worm is on, and there is no fish to land
    expect([game.worms, game.isBaited, game.caught]).toEqual([3, true, 0])
    game.aim(FISH_DEPTH)
    waitUntil(game, () => game.hasFish)
    game.click() // still in the water
    game.aim(OUT)
    wait(game, 5)
    expect([game.hasFish, game.caught]).toEqual([true, 0]) // it hangs there until the click
    game.press("fire")
    expect([game.hasFish, game.caught, game.score]).toEqual([false, 1, 4])
  })

  test("while a fish is on the hook, the others swim past it", () => {
    const game = new FishingHole(() => FISH)
    game.aim(FISH_DEPTH)
    waitUntil(game, () => game.hasFish)
    const passing = new Set<Visitor>()
    for (let frame = 0; frame < 10 / STEP; frame++) {
      game.advance(STEP, NOTHING)
      for (const visitor of game.visitors) if (touches(visitor, game.hook)) passing.add(visitor)
    }
    expect(passing.size).toBeGreaterThan(0)
    for (const visitor of passing) expect(game.visitors.includes(visitor) || isOffScreen(visitor)).toBe(true)
    expect([game.hasFish, game.caught]).toEqual([true, 0])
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

  test("a barrel knocks the fish off where it touches the fish, below the hook", () => {
    let random = FISH
    const game = new FishingHole(() => random)
    game.aim(FISH_DEPTH)
    waitUntil(game, () => game.hasFish)
    game.aim(OUT)
    random = BARRELS
    waitUntil(game, () => game.visitors.some(({ kind }) => kind === "barrel"))
    const barrel = game.visitors.find(({ kind }) => kind === "barrel")!
    game.aim(barrel.y - barrel.height / 2 - game.hook.height / 2 - 1) // the hook just above it, the fish through it
    waitUntil(game, () => !game.hasFish)
    expect(touches(barrel, game.hook)).toBe(false)
  })

  test("nothing in the water meets the hook while it is out, just above the water", () => {
    let random = cycle(FISH)
    const game = new FishingHole(() => random())
    game.aim(SURFACE - 0.1)
    wait(game, 20)
    expect(game.hasFish).toBe(false)
    game.aim(SURFACE + 1) // a little lower, it would
    waitUntil(game, () => game.hasFish)
    game.aim(SURFACE - 0.1)
    random = cycle(0.5, BARRELS, 0.5, 0) // the pause, a barrel, its side, and the top of its depths
    wait(game, 20)
    expect(game.hasFish).toBe(true)
    expect(game.visitors.some(({ kind }) => kind === "barrel")).toBe(true)
    game.aim(SURFACE + 1)
    waitUntil(game, () => !game.hasFish)
  })

  test("a tin of worms swims by only after a minute, and gives one more worm", () => {
    const game = new FishingHole(() => FISH)
    game.aim(OUT)
    for (let frame = 0; frame < 59.9 / STEP; frame++) {
      game.advance(STEP, NOTHING)
      expect(game.visitors.some(({ kind }) => kind === "worms")).toBe(false)
    }
    follow(game, "worms", () => game.worms === 4)
    game.advance(STEP, NOTHING)
    expect(game.worms).toBe(4) // the tin is taken
  })

  test.each(["jellyfish", "shark", "crab"] as const)(
    "a banner warns of the %s a few fish before it comes, only once, and harms nothing",
    (danger) => {
      let random = FISH
      const game = new FishingHole(() => random)
      const isWarned = () => game.visitors.some((visitor) => visitor.kind === "banner" && visitor.warning === danger)
      catchFish(game, WARNED_AT[danger] - 1)
      game.aim(OUT)
      for (let frame = 0; frame < 10 / STEP; frame++) {
        game.advance(STEP, NOTHING)
        expect(isWarned()).toBe(false)
      }
      catchFish(game, 1)
      game.aim(OUT)
      random = 0.99 // which would send anything else from the right
      waitUntil(game, isWarned)
      random = FISH
      const banner = game.visitors.find((visitor) => visitor.kind === "banner" && visitor.warning === danger)!
      expect(banner.speed).toBeGreaterThan(0) // left to right, to be read
      follow(game, banner, () => !game.visitors.includes(banner))
      expect(game.isBaited).toBe(true)
      for (let frame = 0; frame < 10 / STEP; frame++) {
        game.advance(STEP, NOTHING)
        expect(isWarned()).toBe(false)
      }
    },
  )

  test(`from ${FISH_FOR.jellyfish} fish, jellyfish come: they shock the whole line, and a click above the ice puts on a new worm`, () => {
    let random = cycle(JELLYFISH)
    const game = new FishingHole(() => random())
    game.aim(HOOK_RANGE.bottom)
    wait(game, 20)
    expect(game.isBaited).toBe(true) // no jellyfish yet
    random = cycle(FISH)
    catchFish(game, FISH_FOR.jellyfish)
    random = cycle(JELLYFISH) // deep ones
    game.aim(40) // above them
    wait(game, 10)
    game.aim(SURFACE - 0.1) // out of the water, the line too
    wait(game, 10)
    expect(game.isBaited).toBe(true)
    const { worms } = game // perhaps more than at the start, from a tin
    random = cycle(0.5, JELLYFISH, 0.5, 0) // the pause, a jellyfish, its side, and the top of its depths
    const jellyfish = () => game.visitors.filter(({ kind }) => kind === "jellyfish")
    waitUntil(game, () => jellyfish().length > 0 && jellyfish().every(({ depth }) => depth < 40)) // only shallow ones
    game.aim(HOOK_RANGE.bottom) // far below them, the line through them
    waitUntil(game, () => !game.isBaited)
    expect(game.worms).toBe(worms) // none put on yet
    random = cycle(FISH)
    game.aim(FISH_DEPTH) // a fish doesn't bite a bare hook
    wait(game, 10)
    expect(game.hasFish).toBe(false)
    game.click() // still in the water
    expect(game.isBaited).toBe(false)
    const { worms: left } = game // a tin may have come meanwhile
    game.aim(OUT)
    game.click()
    expect([game.isBaited, game.worms]).toEqual([true, left - 1])
  })

  test("losing the worm with none left to put on ends the game", () => {
    let random = FISH
    const game = new FishingHole(() => random)
    catchFish(game, FISH_FOR.jellyfish)
    random = JELLYFISH
    for (let left = game.worms; left > 0; left--) {
      game.aim(HOOK_RANGE.bottom)
      waitUntil(game, () => !game.isBaited)
      game.aim(OUT)
      game.click()
      expect(game.worms).toBe(left - 1)
    }
    game.aim(HOOK_RANGE.bottom)
    waitUntil(game, () => !game.isBaited)
    expect(game.isOver).toBe(true)
    // Then nothing moves, and neither the keys nor the pointer move the hook.
    const frozen = JSON.stringify(game.visitors)
    game.advance(1, new Set(["up"]))
    expect(game.hook.y).toBe(HOOK_RANGE.bottom)
    game.aim(OUT)
    expect([game.hook.y, JSON.stringify(game.visitors)]).toEqual([HOOK_RANGE.bottom, frozen])
  })

  test(`from ${FISH_FOR.shark} fish, sharks come, and bite off the worm and the fish a little above their backs`, () => {
    let random = FISH
    const game = new FishingHole(() => random)
    catchFish(game, FISH_FOR.shark - 1)
    random = SHARKS
    game.aim(OUT)
    wait(game, 20)
    expect(game.visitors.some(({ kind }) => kind === "shark")).toBe(false)
    random = FISH
    catchFish(game, 1)
    game.aim(FISH_DEPTH)
    waitUntil(game, () => game.hasFish)
    game.aim(OUT)
    random = SHARKS
    waitUntil(game, () => game.visitors.some(({ kind }) => kind === "shark"))
    const shark = game.visitors.find(({ kind }) => kind === "shark")!
    const hookAbove = (gap: number) => shark.y - shark.height / 2 - gap - game.hook.height / 2
    game.aim(hookAbove(SHARK_REACH + 0.5)) // they all swim at the same depth
    wait(game, 10)
    expect([game.isBaited, game.hasFish]).toEqual([true, true])
    game.aim(hookAbove(SHARK_REACH - 0.5))
    waitUntil(game, () => !game.isBaited)
    expect(game.hasFish).toBe(false)
  })

  test(`from ${FISH_FOR.crab} fish, the crab comes under the ice and cuts the line unless the hook is out`, () => {
    const game = new FishingHole(() => FISH)
    catchFish(game, FISH_FOR.crab)
    game.aim(FISH_DEPTH + 20)
    waitUntil(game, () => (game.crab?.waited ?? 0) > 0) // by the hole
    const { worms } = game
    wait(game, 2.5)
    expect(game.isBaited).toBe(true) // it waits a moment first
    waitUntil(game, () => !game.isBaited)
    game.aim(OUT)
    game.click()
    waitUntil(game, () => game.crab === undefined)
    waitUntil(game, () => game.crab !== undefined)
    waitUntil(game, () => game.crab === undefined)
    expect([game.isBaited, game.worms]).toEqual([true, worms - 1])
  })

  test(`after ${FISH_FOR.bigFish} fish the big fish comes, turns back, and only the fish on the hook catches it`, () => {
    let random = FISH
    const game = new FishingHole(() => random)
    catchFish(game, FISH_FOR.bigFish)
    expect(game.level).toBe(5)
    random = BIG_FISH // which would send a second, if it could come
    waitUntil(game, () => game.visitors.some(({ kind }) => kind === "bigFish"))
    const bigFish = game.visitors.find(({ kind }) => kind === "bigFish")!
    const way = Math.sign(bigFish.speed)
    expect(way).toBe(1) // it first comes from the left
    game.aim(OUT)
    for (let i = 0; Math.sign(bigFish.speed) === way && i < 120 / STEP; i++) {
      game.advance(STEP, NOTHING)
      expect(game.visitors.filter(({ kind }) => kind === "bigFish")).toHaveLength(1)
    }
    expect([Math.sign(bigFish.speed), game.visitors.includes(bigFish)]).toEqual([-way, true])
    random = FISH
    const touchesHook = () => touches(bigFish, game.hook)
    fishUntil(game, bigFish.y, OUT, () => game.isBaited && touchesHook()) // it passes the worm
    expect(game.isOver).toBe(false)
    // With the hook in the big fish's lower edge, the fish on the hook hangs clear below it.
    const { y, height } = bigFish
    const hangsClear = y + (height + HOOKED_FISH.height) / 2 - HOOKED_FISH.below + 0.5
    fishUntil(game, FISH_DEPTH, hangsClear, () => game.hasFish && touchesHook())
    expect(game.isOver).toBe(false)
    // With the hook just above the big fish, the fish on the hook reaches it.
    fishUntil(game, FISH_DEPTH, y - height / 2 - 2, () => game.isOver)
    expect(game.hasWon).toBe(true)
    expect(game.score).toBe(FISH_FOR.bigFish * 4 + 100)
  })

  test("things meet the hook one at a time: a barrel that knocks the fish off first leaves the big fish nothing", () => {
    let random = FISH
    const game = new FishingHole(() => random)
    catchFish(game, FISH_FOR.bigFish)
    fishUntil(game, FISH_DEPTH, OUT, () => game.hasFish)
    game.aim(OUT)
    random = 8.5 / 14 // a barrel, among all that may come by now
    waitUntil(game, () => game.visitors.some(({ kind }) => kind === "barrel"))
    random = BIG_FISH
    waitUntil(game, () => game.visitors.some(({ kind }) => kind === "bigFish"))
    random = FISH
    const barrel = game.visitors.find(({ kind }) => kind === "barrel")!
    const bigFish = game.visitors.find(({ kind }) => kind === "bigFish")!
    expect(game.visitors.indexOf(barrel)).toBeLessThan(game.visitors.indexOf(bigFish))
    // Both are put on the fish on the hook, out of the water, and then the hook goes in.
    const depth = SURFACE + 10
    for (const visitor of [barrel, bigFish]) {
      visitor.x = game.hook.x
      visitor.depth = depth + HOOKED_FISH.below
    }
    game.aim(depth)
    game.advance(STEP, NOTHING)
    expect([game.hasFish, game.hasWon]).toEqual([false, false])
  })
})
