import { expect, test } from "vitest"
import { FrostyFour } from "../../src/sim/frostyFour"

function play(...columns: number[]): FrostyFour {
  const game = new FrostyFour()
  for (const column of columns) game.drop(column)
  return game
}

test.each([
  ["across", [0, 0, 1, 1, 2, 2, 3]],
  ["upward", [5, 6, 5, 6, 5, 6, 5]],
  ["rising", [0, 1, 1, 2, 2, 3, 2, 3, 3, 6, 3]],
  ["falling", [6, 5, 5, 4, 4, 3, 4, 3, 3, 0, 3]],
  ["across, with the last token in the middle", [0, 0, 1, 1, 3, 3, 2]],
])("four in a line win: %s", (_, columns) => {
  expect(play(...columns.slice(0, -1)).winner).toBeUndefined()
  const game = play(...columns)
  expect(game.winner).toBe(0)
  expect(game.line).toHaveLength(4)
  expect([0, 1, 2, 3, 4, 5, 6].some((column) => game.canDrop(column))).toBe(false)
})

test("a full column and columns that don't exist take no token, and the turn stays", () => {
  const game = play(3, 3, 3, 3, 3, 3)
  for (const column of [3, -1, 7, 1.5, Number.NaN]) {
    game.drop(column)
    expect(game.turn).toBe(0)
  }
})

test("a full board without a line is a draw", () => {
  const columns = "010101101010 232323323232 454545545454 666666".replaceAll(" ", "")
  const game = play(...Array.from(columns, Number))
  expect(game.winner).toBeUndefined()
  expect(game.isDraw).toBe(true)
})

test("undo takes back one token at a time, even the winning one", () => {
  const game = play(0, 0, 1, 1, 2, 2, 3)
  game.undo()
  expect(game.winner).toBeUndefined()
  expect(game.at({ column: 3, row: 0 })).toBeUndefined()
  expect(game.turn).toBe(0)
  for (let i = 0; i < 6; i++) game.undo()
  expect(game.canUndo).toBe(false)
})
