import { expect, test } from "vitest"
import { baking, dueling, POSES, snowballAt, SPRINT, STANDING } from "../../src/render/poses"
import { DRESSING, DUEL, HONOR, HOOPS, type Pose, RACE, TURNS } from "../../src/sim/pose"

test.each(Object.keys(POSES) as Pose[])("%s only ever moves a penguin by believable amounts", (pose) => {
  const most = { turn: 0, distance: 0, angle: 0 }
  for (let time = 0; time < 30; time += 0.01) {
    const stance = { ...STANDING }
    POSES[pose](time, stance)
    const { turn, lift, leftStep, rightStep, stretch, ...angles } = stance
    most.turn = Math.max(most.turn, Math.abs(turn)) // which stays "not a number" once it is
    most.distance = Math.max(most.distance, ...[lift, leftStep, rightStep, stretch].map(Math.abs))
    most.angle = Math.max(most.angle, ...Object.values(angles).map(Math.abs))
  }
  expect(most.turn).toBeLessThan(Infinity)
  expect(most.distance).toBeLessThanOrEqual(0.15)
  expect(most.angle).toBeLessThan(2.4)
})

test("a snowball is picked up, flies over and lands where the other penguin stands", () => {
  const distance = 3
  expect(snowballAt(0, distance)).toBeUndefined()
  let last = snowballAt(1.06, distance)! // just thrown
  let highest = 0
  for (let time = 1.07; time < 1.59; time += 0.01) {
    const ball = snowballAt(time, distance)!
    expect(ball.ahead).toBeGreaterThan(last.ahead)
    highest = Math.max(highest, ball.up)
    last = ball
  }
  expect(last.ahead).toBeCloseTo(distance, 0)
  expect(highest).toBeGreaterThan(0.6)
  expect(snowballAt(2, distance)).toBeUndefined()
})

test("a snowball thrown at a height of its own goes up over a wall and hits it there", () => {
  const [distance, hitUp] = [3, 1]
  expect(snowballAt(1.59, distance, hitUp)!.up).toBeCloseTo(hitUp, 0)
  expect(snowballAt(1.7, distance, hitUp)).toMatchObject({ ahead: distance, up: hitUp })
  expect(snowballAt(1.3, distance, hitUp)!.up).toBeGreaterThan(snowballAt(1.3, distance)!.up + 0.3)
})

test("in a duel, one of the two wins each round, by the element that beats the other's, and both win some", () => {
  const wins = new Set<string>()
  for (let round = 0; round < 4 * DUEL.rounds; round++) {
    const time = (round + 0.5) * DUEL.round
    const [one, other] = [dueling(time), dueling(time + TURNS.duel)]
    expect(one.t).toBeCloseTo(DUEL.round / 2)
    expect(one.isWinner).toBe(!other.isWinner)
    wins.add(one.isWinner ? `one: ${one.card} beats ${other.card}` : `other: ${other.card} beats ${one.card}`)
  }
  const ways = ["fire beats snow", "snow beats water", "water beats fire"]
  expect(wins).toEqual(new Set(ways.flatMap((way) => [`one: ${way}`, `other: ${way}`])))
})

test("before a great door one bows deep until it opens, looks in upright, and bows again once it is shutting", () => {
  const times = [1.3, (HONOR.opens + HONOR.shut) / 2, (HONOR.shut + HONOR.lasts) / 2]
  const [before, meanwhile, after] = times.map((time) => stanceOf("honor", time).bow)
  expect(Math.min(before!, after!)).toBeGreaterThan(0.4)
  expect(meanwhile).toBeLessThan(0.1)
})

test("the chef has turned all the way around to the oven whenever the pizza is on its way in or out", () => {
  const reaching = Array.from({ length: 400 }, (_, k) => k / 10).filter((time) => baking(time).reach > 0)
  for (const time of reaching) expect([baking(time).turn, stanceOf("cook", time).turn]).toEqual([Math.PI, Math.PI])
  expect(Math.max(...reaching.map((time) => baking(time).reach))).toBeCloseTo(1)
  expect(baking(0).turn).toBe(0)
})

/** How a penguin holds itself in a pose, after so many seconds. */
function stanceOf(pose: Pose, time: number) {
  const stance = { ...STANDING }
  POSES[pose](time, stance)
  return stance
}

/** The most of something in one of the exercises. */
function mostIn(part: number, of: (stance: typeof STANDING) => number) {
  const stances = Array.from({ length: 40 }, (_, k) => stanceOf("aerobics", part * 4 + k / 10))
  return Math.max(...stances.map(of))
}

test("a class squats, bends to the side, marches and does jumping jacks, four seconds each", () => {
  expect(mostIn(0, ({ stretch }) => -stretch)).toBeGreaterThan(0.1)
  expect(mostIn(1, ({ lean }) => Math.abs(lean))).toBeGreaterThan(0.25)
  expect(mostIn(2, ({ leftToes }) => leftToes)).toBeGreaterThan(0.4)
  expect(mostIn(3, ({ leftOut, rightOut }) => Math.min(leftOut, rightOut))).toBeGreaterThan(1.7)
  for (const part of [1, 2])
    expect(mostIn(part, ({ leftOut, rightOut }) => Math.min(leftOut, rightOut))).toBeLessThan(1)
})

test("a runner lies on its belly between sliding off and getting up", () => {
  const { lies, getsUp, returns } = SPRINT
  for (const time of [lies, getsUp - 0.1]) expect(stanceOf("sprint", time).bow).toBeGreaterThan(1)
  for (const time of [5, getsUp + 0.1, returns + 0.1]) expect(Math.abs(stanceOf("sprint", time).bow)).toBeLessThan(0.2)
})

/** How far to and fro one goes in some seconds before the television. */
function rocks(from: number, to: number) {
  const bows = Array.from({ length: 40 }, (_, k) => stanceOf("laugh", from + ((to - from) * k) / 40).bow)
  return Math.max(...bows) - Math.min(...bows)
}

test("those before the television sit still, and laugh every 12 seconds", () => {
  for (const start of [0, 12, 24]) {
    expect(rocks(start, start + 7)).toBeLessThan(0.01)
    expect(rocks(start + 8.5, start + 10.5)).toBeGreaterThan(0.3)
  }
})

test("of two at the fitting rooms, one at a time turns around once, and the other one shakes its head and later claps", () => {
  const answers = Array.from({ length: DRESSING.turns }, (_, k) => {
    const moments = Array.from({ length: 60 }, (__, i) => k * DRESSING.lasts + DRESSING.back + 0.1 + i / 20)
    const [turning, answering] = k % 2 ? [TURNS.dress, 0] : [0, TURNS.dress]
    const turned = moments.map((time) => stanceOf("dress", time + turning).turn)
    expect(Math.max(...turned)).toBeCloseTo(2 * Math.PI)
    const other = moments.map((time) => stanceOf("dress", time + answering))
    const shakes = other.some(({ turn }) => Math.abs(turn) > 0.3)
    const claps = other.some(({ leftForward }) => leftForward > 0.8)
    return `${shakes ? "no" : ""}${claps ? "yes" : ""}`
  })
  expect(answers).toEqual(["no", "no", "yes", "yes"])
})

/** How often the feet of a racer go to and fro from one moment to another. */
function strokes(from: number, to: number) {
  const steps = Array.from({ length: (to - from) * 100 }, (_, i) => {
    const { leftStep, rightStep } = stanceOf("race", from + i / 100)
    return leftStep > rightStep
  })
  return steps.filter((step, i) => i > 0 && step !== steps[i - 1]).length
}

test("two who race on bikes pedal faster and faster", () => {
  expect(strokes(0, 5)).toBeGreaterThan(5)
  expect(strokes(RACE.ends - 5, RACE.ends)).toBeGreaterThan(1.8 * strokes(0, 5))
})

test("whoever catches the basketball holds its flippers as it does when its own turn begins", () => {
  // Turns of the one who began, and of the other one, who is a round ahead.
  for (const turn of [1, 3, HOOPS.turns + 1, HOOPS.turns + 3, HOOPS.turns + 5]) {
    const catches = stanceOf("hoops", turn * HOOPS.lasts + HOOPS.caught)
    const begins = stanceOf("hoops", (turn + 1) * HOOPS.lasts)
    expect(catches.leftForward).toBeGreaterThan(0.8)
    for (const name of ["leftForward", "rightForward", "leftOut", "rightOut"] as const)
      expect(catches[name]).toBeCloseTo(begins[name])
  }
})

test("both who shoot hoops cheer when the ball goes in, and shake their heads when it misses", () => {
  const answers = Array.from({ length: HOOPS.turns }, (_, k) =>
    [0, TURNS.hoops].map((ahead) => {
      const start = ahead + k * HOOPS.lasts + HOOPS.hits
      const stances = Array.from({ length: 20 }, (__, i) => stanceOf("hoops", start + i / 12))
      const cheers = stances.some(({ leftOut }) => leftOut > 1.4)
      return `${cheers ? "yes" : ""}${stances.some(({ turn }) => Math.abs(turn) > 0.3) ? "no" : ""}`
    }),
  )
  expect(answers.map(([one, other]) => (one === other ? one : "differ"))).toEqual([
    "yes",
    "no",
    "yes",
    "yes",
    "no",
    "yes",
  ])
})

test("whoever steers leans to the side it turns the wheel to", () => {
  const leans = Array.from({ length: 60 }, (_, i) => {
    const { lean, leftForward, rightForward } = stanceOf("steer", i / 10)
    expect(lean * (rightForward - leftForward)).toBeGreaterThanOrEqual(0) // the lower flipper is on that side
    return lean
  })
  expect(Math.min(...leans)).toBeLessThan(-0.1)
  expect(Math.max(...leans)).toBeGreaterThan(0.1)
})
