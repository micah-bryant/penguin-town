import { expect, test } from "vitest"
import { CHECKERS, type CheckersKind, type CheckersPosition } from "../../src/sim/checkers"
import { rowOf, type Rules } from "../../src/sim/boardGame"
import { countGames, nameOf, play, square } from "./boards"

/** Sets up the board from rows, top first: o and x are men of the two players, O and X their kings. */
function setUp(...rows: string[]): CheckersPosition {
  const squares = rows.toReversed().flatMap((row) =>
    Array.from(row, (letter) => {
      if (letter === ".") return undefined
      const kind: CheckersKind = letter === letter.toUpperCase() ? "king" : "man"
      return { kind, player: letter.toLowerCase() === "o" ? (0 as const) : (1 as const) }
    }),
  )
  return { squares, turn: 0 }
}
const EMPTY = "........"
const allMoves = (position: CheckersPosition) =>
  CHECKERS.moves(position).flatMap((targets, from) => targets.map((to) => nameOf(from) + nameOf(to)))

/** The rules as American checkers has them, with captures a must: only for counting games as others have. */
const AMERICAN: Rules<CheckersPosition> = {
  ...CHECKERS,
  moves(position) {
    const moves = CHECKERS.moves(position)
    const captures = moves.map((targets, from) => targets.filter((to) => Math.abs(rowOf(to) - rowOf(from)) === 2))
    return captures.some((targets) => targets.length > 0) ? captures : moves
  },
}

// From https://aartbik.blogspot.com/2009/02/perft-for-checkers.html, which counts with captures a must. Leaving out
// the moves that the free rules add checks every other way pieces go and capture.
test("as many games are possible as others have counted", () => {
  expect([1, 2, 3, 4, 5, 6].map((turns) => countGames(AMERICAN, AMERICAN.start(0), turns))).toEqual([
    7, 49, 302, 1469, 7361, 36768,
  ])
})

// The b2 man can capture twice, and the h2 man can only step.
const TWO_CAPTURES = setUp(EMPTY, EMPTY, EMPTY, "....x...", EMPTY, "..x.....", ".o.....o", EMPTY)

test("a capture is a choice: any piece may step instead", () => {
  expect(allMoves(TWO_CAPTURES).toSorted()).toEqual(["b2a3", "b2d4", "h2g3"])
  const stepped = CHECKERS.after(TWO_CAPTURES, square("h2"), square("g3"))
  expect(stepped.turn).toBe(1)
  expect(stepped.squares.filter(Boolean)).toHaveLength(4)
})

test("a piece that has captured may go on capturing, and then the other player has lost", () => {
  const halfway = CHECKERS.after(TWO_CAPTURES, square("b2"), square("d4"))
  expect(halfway.turn).toBe(0)
  expect(allMoves(halfway)).toEqual(["d4f6", "d4d4"]) // no other piece moves
  const end = CHECKERS.after(halfway, square("d4"), square("f6"))
  expect(end.turn).toBe(1)
  expect(end.squares.filter(Boolean)).toHaveLength(2)
  expect(allMoves(end)).toEqual([])
})

test("a piece that has captured may stop instead, which ends the turn", () => {
  const halfway = CHECKERS.after(TWO_CAPTURES, square("b2"), square("d4"))
  const stopped = CHECKERS.after(halfway, square("d4"), square("d4"))
  expect(stopped).toEqual({ squares: halfway.squares, turn: 1 })
  expect(allMoves(stopped)).toContain("e5f4")
})

test("a man that gets across becomes a king, for both players", () => {
  const start = setUp(EMPTY, ".o......", EMPTY, EMPTY, EMPTY, EMPTY, "..x.....", EMPTY)
  expect(CHECKERS.after(start, square("b7"), square("a8")).squares[square("a8")]).toEqual({ player: 0, kind: "king" })
  expect(CHECKERS.after(start, square("c2"), square("b1")).squares[square("b1")]).toEqual({ player: 1, kind: "king" })
})

test.each([
  ["a man becomes a king there, which ends its turn", "o", 1],
  ["a king goes on", "O", 0],
])("a capture that reaches the far side, with another one possible: %s", (_, letter, turn) => {
  const start = setUp(EMPTY, "..x.x...", `.${letter}......`, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
  expect(CHECKERS.after(start, square("b6"), square("d8")).turn).toBe(turn)
})

/** Moves with one more row above a piece of the other player. */
const movesFrom = (row: string) => allMoves(setUp(EMPTY, EMPTY, EMPTY, row, ".x......", EMPTY, EMPTY, EMPTY)).toSorted()

test("men only go forward, kings go and capture both ways", () => {
  expect(movesFrom("..o.....")).toEqual(["c5b6", "c5d6"])
  expect(movesFrom("..O.....")).toEqual(["c5a3", "c5b6", "c5d4", "c5d6"])
  expect(movesFrom("......O.")).toEqual(["g5f4", "g5f6", "g5h4", "g5h6"])
})

test("the player who is asked to starts", () => {
  expect(CHECKERS.start(1).turn).toBe(1)
})

test("moves that aren't allowed change nothing, and undo goes back to the start", () => {
  const game = play<CheckersKind, CheckersPosition>(CHECKERS, "a3b4 b6a5")
  const before = game.position
  for (const [from, to] of [
    [square("b4"), square("b5")],
    [square("a5"), square("b4")],
    [square("b4"), square("b4")], // stopping, which only ends a chain of captures
    [-1, 0],
    [64, 1],
    [0.5, Number.NaN],
  ] as const)
    game.move({ from, to })
  expect(game.position).toBe(before)
  game.undo()
  game.undo()
  expect(game.canUndo).toBe(false)
  expect(game.position).toEqual(CHECKERS.start(0))
})
