import { describe, expect, test } from "vitest"
import type { Key } from "../../src/sim/arcade"
import { ColdFeet } from "../../src/sim/coldFeet"
import { COLD_FEET_LEVELS } from "../../src/sim/coldFeetLevels"
import { COLUMNS, NutsAndGears, ROWS } from "../../src/sim/nutsAndGears"
import { SnowInvaders } from "../../src/sim/snowInvaders"
import { StarRun } from "../../src/sim/starRun"
import { STAR_RUN_LEVELS } from "../../src/sim/starRunLevels"

/** The time between two pictures, in seconds. */
const STEP = 1 / 60
const NOTHING: ReadonlySet<Key> = new Set()
const FIRE: ReadonlySet<Key> = new Set(["fire"])

function wait(game: { advance(seconds: number, held: ReadonlySet<Key>): void }, seconds: number, held = NOTHING) {
  for (let i = 0; i < seconds / STEP; i++) game.advance(STEP, held)
}

const never = () => 1
const always = () => 0

/**
 * Plays a level of Star Run: each shot is the first one that hits something new, from any place and after any wait.
 * Returns the game and the number of shots it took, or undefined if the shots weren't enough.
 */
function win(level: number) {
  type Plan = { wait: number; x: number }[]
  const replay = (plan: Plan) => {
    const game = new StarRun(level)
    for (const { wait: pause, x } of plan) {
      wait(game, pause)
      while (Math.abs(game.ship.x - x) > 1) game.advance(STEP, new Set<Key>([game.ship.x < x ? "right" : "left"]))
      game.press("fire")
      for (let i = 0; game.shots.length > 0 && i < 120; i++) game.advance(STEP, NOTHING)
    }
    return game
  }
  const countHits = (game: StarRun) => {
    if (game.level > level || game.hasWon) return Infinity
    if (game.lives < 3) return -1
    return game.targets.filter(({ isHit }) => isHit).length + (game.switch ? 0 : 1)
  }
  const tries = Array.from({ length: 15 }, (_, i) => i * 0.4).flatMap((pause) =>
    Array.from({ length: 19 }, (_, i) => ({ wait: pause, x: 5 + i * 5 })),
  )
  const plan: Plan = []
  while (plan.length < STAR_RUN_LEVELS[level - 1]!.shots) {
    const before = countHits(replay(plan))
    const next = tries.find((each) => countHits(replay([...plan, each])) > before)
    if (!next) return undefined
    plan.push(next)
    const game = replay(plan)
    if (countHits(game) === Infinity) return { game, shots: plan.length }
  }
  return undefined
}

/** Fires every shot of a level from where the ship is, and waits until they are gone. */
function fireAll(game: StarRun) {
  while (game.shotsLeft > 0) {
    game.press("fire")
    wait(game, 0.4)
  }
}

const KEYS: Record<string, Key> = { l: "left", r: "right", u: "up", d: "down" }
// One way for each level to melt all of the ice.
const SOLUTIONS = [
  "rrululdl",
  "dllllurrrullu",
  "ldrruuuldluurrrdr",
  "urulldddrrurdruulurur",
  "rdrrulldlddrurrrddluldlll",
  "llldrdlllddrrrurdruuulddlllll",
  "luurdrurrdlulddddlulddrrruuurdddr",
  "dluuulddluuluurdrurrdldrdldldlluulddl",
  "llulluurrullurrrrdldrddluruldllddlluuuldddl",
  "urddlldldluluruuldldddrrururuluurdllulurrrrdrur",
  "rrrrrrddddldldluldlluruuulurrrdldrdruruuldrdldllulldl",
  "luurdrdddlldrrruuruluruurullddluulldrrurdrrddddddlulullllul",
]

/** A game of Cold Feet at the start of a level. */
function coldFeetAt(level: number): ColdFeet {
  const game = new ColdFeet()
  walk(game, SOLUTIONS.slice(0, level - 1).join(""))
  expect(game.level).toBe(level)
  return game
}
function walk(game: ColdFeet, steps: string) {
  for (const step of steps) game.press(KEYS[step]!)
}

/** Finds parts with exactly as many nuts as asked for. */
function find(game: NutsAndGears) {
  const parts = game.piles.flatMap((pile, column) => pile.map(({ nuts }, row) => ({ column, row, nuts })))
  const search = (from: number, left: number): typeof parts | undefined => {
    if (left === 0) return []
    for (let i = from; i < parts.length; i++) {
      const rest = parts[i]!.nuts <= left ? search(i + 1, left - parts[i]!.nuts) : undefined
      if (rest) return [parts[i]!, ...rest]
    }
    return undefined
  }
  return search(0, game.target)!
}
const countParts = (game: NutsAndGears) => game.piles.flat().length

describe("Snow Invaders", () => {
  test("a snowball takes away the invader it hits and scores", () => {
    const game = new SnowInvaders(never)
    game.advance(STEP, FIRE)
    wait(game, 1)
    expect(game.invaders).toHaveLength(31)
    expect(game.snowballs).toHaveLength(0)
    expect(game.score).toBe(20) // it was in the second row from below
  })

  test("only the invaders in front drop icicles, and they cost lives until the game is over", () => {
    const game = new SnowInvaders(always)
    game.advance(STEP, NOTHING)
    expect(game.icicles).toHaveLength(8) // one for each file
    const front = Math.max(...game.invaders.map(({ y }) => y))
    for (const { y } of game.icicles) expect(y).toBeGreaterThan(front)
    while (game.lives === 3) game.advance(STEP, NOTHING)
    expect(game.lives).toBe(2)
    wait(game, 10)
    expect(game.isOver).toBe(true)
  })

  test("after being hit, the player is safe for a moment", () => {
    let areDropping = false
    const game = new SnowInvaders(() => (areDropping ? 0 : 1))
    const front = () => Math.max(...game.invaders.map(({ y }) => y))
    while (front() < 85) game.advance(STEP, NOTHING) // from this close, icicles arrive in half a second
    areDropping = true
    while (game.lives === 3) game.advance(STEP, NOTHING)
    wait(game, 1.4)
    expect(game.lives).toBe(2)
    wait(game, 1)
    expect(game.lives).toBe(1)
  })

  test("holding the key throws again only after a moment", () => {
    const game = new SnowInvaders(never)
    wait(game, 0.4, FIRE)
    expect(game.snowballs).toHaveLength(1)
    wait(game, 0.1, FIRE)
    expect(game.snowballs).toHaveLength(2)
  })

  test("invaders that aren't stopped reach the player and end the game", () => {
    const game = new SnowInvaders(never)
    const start = game.invaders[0]!.y
    for (let i = 0; i < 200 / STEP && !game.isOver; i++) {
      game.advance(STEP, NOTHING)
      for (const { x } of game.invaders) expect(Math.abs(x - 50)).toBeLessThanOrEqual(46.5) // on the screen
    }
    expect(game.invaders[0]!.y).toBeGreaterThan(start)
    expect(game.isOver).toBe(true)
  })

  test("invaders go faster the fewer are left, and after the last comes the next level", () => {
    const game = new SnowInvaders(never)
    /** How far the last invader goes in one step, for each number of invaders. */
    const speeds = new Map<number, number>()
    for (let i = 0; game.level === 1 && i < 60 * 60; i++) {
      const aim = game.invaders.at(-1)!.x - game.player.x
      const way: Key[] = Math.abs(aim) < 1 ? [] : [aim > 0 ? "right" : "left"]
      const { x } = game.invaders.at(-1)!
      const count = game.invaders.length
      game.advance(STEP, new Set<Key>(["fire", ...way]))
      if (game.invaders.length === count) speeds.set(count, Math.abs(game.invaders.at(-1)!.x - x))
    }
    expect(game.level).toBe(2)
    expect(game.invaders).toHaveLength(32)
    expect(speeds.get(2)).toBeGreaterThan(2 * speeds.get(32)!)
  })
})

describe("Star Run", () => {
  test.each(STAR_RUN_LEVELS.map((_, i) => i + 1))("level %i can be won, and shots that are left score", (level) => {
    const { game, shots } = win(level)!
    const { targets, shots: allShots } = STAR_RUN_LEVELS[level - 1]!
    expect(game.score).toBe(20 * targets.length + 10 * (allShots - shots))
  })

  test("without shots left, the same level starts again with one life less and without its points", () => {
    const game = new StarRun(4)
    for (const lives of [2, 1, 0]) {
      fireAll(game)
      expect(game.targets.some(({ isHit }) => isHit)).toBe(true)
      expect(game.score).toBeGreaterThan(0)
      for (let i = 0; game.shotsLeft === 0 && !game.isOver && i < 120; i++) game.advance(STEP, NOTHING)
      expect(game.lives).toBe(lives)
      expect(game.level).toBe(4)
      expect(game.score).toBe(0)
      expect(game.isOver || game.targets.every(({ isHit }) => !isHit)).toBe(true)
    }
    expect(game.isOver).toBe(true)
    expect(game.hasWon).toBe(false)
  })

  test.each([
    ["a target that was hit", 4],
    ["a wall", 3],
    ["a closed gate", 5],
  ])("%s is in the way of shots", (_, level) => {
    const game = new StarRun(level) // the ship starts in the middle, right below what is in the way
    while (game.shotsLeft > 1) {
      game.press("fire")
      wait(game, 1)
    }
    expect(game.targets[0]!.isHit).toBe(false)
  })

  test("the next shot takes a moment", () => {
    const game = new StarRun()
    game.press("fire")
    game.press("fire")
    expect(game.shots).toHaveLength(1)
  })
})

describe("Cold Feet", () => {
  test("every level can be melted completely", () => {
    const game = new ColdFeet()
    for (const [i, steps] of SOLUTIONS.entries()) {
      expect(game.level).toBe(i + 1)
      const before = game.score
      walk(game, steps)
      expect(game.score - before).toBe(steps.length * 5 + 100)
    }
    expect(SOLUTIONS).toHaveLength(COLD_FEET_LEVELS.length)
    expect(game.isOver).toBe(true)
  })

  test("melted ice can't be crossed, and starting again brings it back", () => {
    const game = new ColdFeet()
    const { x, y } = game.at
    game.press("right")
    game.press("left")
    expect(game.at).toEqual({ x: x + 1, y })
    expect(game.tiles[y]![x]).toBe("~")
    game.press("fire")
    expect(game.at).toEqual({ x, y })
    expect(game.score).toBe(0)
  })

  test("walls stop the pet, and leaving ice behind gives no bonus", () => {
    const game = new ColdFeet()
    const { at } = game
    walk(game, "l")
    expect(game.at).toEqual(at)
    walk(game, "ul") // the shortest way to the exit
    expect(game.level).toBe(2)
    expect(game.score).toBe(2 * 5)
  })

  test("a lock needs a key and uses it up", () => {
    const game = coldFeetAt(4)
    walk(game, "drr")
    const before = game.at
    walk(game, "r") // into the lock
    expect(game.at).toEqual(before)
    game.press("fire")
    walk(game, "r")
    expect(game.keys).toBe(1)
    walk(game, "rrd")
    expect(game.at).toEqual({ x: 5, y: 5 })
    expect(game.keys).toBe(0)
  })

  test("the pet is stuck when no way is left", () => {
    const game = new ColdFeet()
    walk(game, "uurddr")
    expect(game.isStuck).toBe(false)
    walk(game, "u")
    expect(game.isStuck).toBe(true)
  })

  test("holding a key walks on, and the newest of two keys counts", () => {
    const game = new ColdFeet()
    const { x, y } = game.at
    wait(game, 0.4, new Set<Key>(["right"]))
    expect(game.at).toEqual({ x, y }) // a level starts with a moment without steps
    wait(game, 0.15, new Set<Key>(["right", "up"]))
    expect(game.at).toEqual({ x, y: y - 1 })
    wait(game, 0.2, new Set<Key>(["right", "up"]))
    expect(game.at).toEqual({ x, y: y - 2 })
  })
})

describe("Nuts & Gears", () => {
  test("parts with the right number of nuts go away, there is always a next number, and a clear board is a level", () => {
    let seed = 1
    const game = new NutsAndGears(() => (seed = (seed * 16807) % 2147483647) / 2147483647)
    for (let level = 1; level < 11; level++) {
      expect(countParts(game)).toBe(4 * COLUMNS) // four rows to begin with
      while (game.level === level) {
        const { score, target } = game
        for (const part of find(game)) game.pick(part)
        expect(game.score).toBe(score + 10 * target)
      }
    }
    expect(Math.max(...game.piles.flat().map(({ nuts }) => nuts))).toBeGreaterThan(3) // which is the most at first
    const before = countParts(game)
    wait(game, 5.1) // rows come faster than at first as well
    expect(countParts(game)).toBe(before + COLUMNS)
  })

  test("the arrow keys and the space bar pick parts as well", () => {
    const game = new NutsAndGears(always)
    game.press("left")
    game.press("up")
    game.press("fire")
    expect(game.piles[2]![1]!.isPicked).toBe(true)
  })

  test("a part that was picked can be put back", () => {
    const game = new NutsAndGears(always) // every part has one nut, and the number to make is two
    expect(game.target).toBe(2)
    game.pick({ column: 0, row: 0 })
    expect(game.sum).toBe(1)
    game.pick({ column: 0, row: 0 })
    expect(game.sum).toBe(0)
    expect(game.score).toBe(0)
  })

  test("too many nuts bring another row, and put everything back", () => {
    const rolls = [0.5, 0.5] // two nuts in the first two parts, three in the rest
    const game = new NutsAndGears(() => rolls.shift() ?? 0.99)
    const before = countParts(game)
    const parts = game.piles.flatMap((pile, column) => pile.map(({ nuts }, row) => ({ column, row, nuts })))
    let sum = 0
    for (const part of parts) {
      if (sum > game.target) break
      if (sum + part.nuts === game.target) continue
      sum += part.nuts
      game.pick(part)
    }
    expect(sum).toBeGreaterThan(game.target)
    expect(game.sum).toBe(0)
    expect(countParts(game)).toBe(before + COLUMNS)
    expect(game.score).toBe(0)
  })

  test("rows keep coming until a pile is too high", () => {
    const game = new NutsAndGears()
    wait(game, 15)
    expect(countParts(game)).toBe(5 * COLUMNS)
    wait(game, 120)
    expect(game.isOver).toBe(true)
    expect(countParts(game)).toBe(ROWS * COLUMNS)
  })
})
