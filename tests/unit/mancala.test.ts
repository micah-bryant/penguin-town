import { expect, test } from "vitest"
import { Mancala } from "../../src/sim/mancala"

/** The first player's cups are 0 to 5 and their store is 6. The other's are 7 to 12, and 13. */
function play(...cups: number[]): Mancala {
  const game = new Mancala()
  for (const cup of cups) game.sow(cup)
  return game
}
const board = (game: Mancala) => Array.from({ length: 14 }, (_, hole) => game.beansIn(hole))

test("a cup's beans go one by one into the next holes, and then it's the other player's turn", () => {
  const game = play(0)
  expect(board(game)).toEqual([0, 5, 5, 5, 5, 4, 0, 4, 4, 4, 4, 4, 4, 0])
  expect(game.last?.sown).toEqual([1, 2, 3, 4])
  expect(game.turn).toBe(1)
})

test.each([
  ["first", 0, 2, 6],
  ["second", 1, 9, 13],
] as const)("ending in your own store gives another turn: the %s player", (_, player, cup, store) => {
  const game = new Mancala(player)
  game.sow(cup)
  expect(game.beansIn(store)).toBe(1)
  expect(game.turn).toBe(player)
})

test("ending in your own empty cup captures the beans across from it, and the last bean", () => {
  const game = play(5, 12) // empties cup 5, across from cup 7
  expect([game.beansIn(5), game.beansIn(6), game.beansIn(7)]).toEqual([0, 1, 5])
  game.sow(0)
  expect([game.beansIn(5), game.beansIn(6), game.beansIn(7)]).toEqual([0, 7, 0])
  expect(game.last?.captured).toBe(5)
  expect(game.turn).toBe(1)
})

test.each([
  ["with nothing across from it", [5, 7, 1], 5],
  ["of the other player", [0, 10], 0],
])("ending in an empty cup %s captures nothing", (_, cups, end) => {
  const game = play(...cups)
  expect(game.last?.sown.at(-1)).toBe(end)
  expect(game.beansIn(end)).toBe(1)
  expect(game.last?.captured).toBe(0)
})

test("empty cups, the other player's cups and stores can't be sown", () => {
  const game = play(2) // the same player goes again
  const before = board(game)
  for (const hole of [2, 6, 7, 13, -1, 14, 0.5, Number.NaN]) game.sow(hole)
  expect(board(game)).toEqual(before)
  expect(game.turn).toBe(0)
})

// Each way picks other cups. The scores include the beans that were left on a side at the end.
test.each([
  [0, 12, 36],
  [1, 23, 25],
  [2, 33, 15],
  [3, 20, 28],
])("a whole game keeps every bean until one side is empty: way %i", (way, first, second) => {
  const game = new Mancala(way % 2 === 0 ? 0 : 1)
  for (let move = 0; !game.isOver && move < 200; move++) {
    const open = Array.from({ length: 14 }, (_, hole) => hole).filter((hole) => game.canSow(hole))
    const theirStore = game.turn === 0 ? 13 : 6
    game.sow(open[(move * way) % open.length]!)
    expect(game.last!.sown).not.toContain(theirStore)
    expect(board(game).reduce((sum, beans) => sum + beans)).toBe(48)
  }
  expect(board(game)).toEqual([0, 0, 0, 0, 0, 0, first, 0, 0, 0, 0, 0, 0, second])
})

test("undo takes back one turn at a time, with what it captured", () => {
  const game = play(5, 12, 0)
  game.undo()
  expect(board(game)).toEqual(board(play(5, 12)))
  expect(game.turn).toBe(0)
  game.undo()
  game.undo()
  expect(board(game)).toEqual(board(new Mancala()))
  expect(game.canUndo).toBe(false)
})
