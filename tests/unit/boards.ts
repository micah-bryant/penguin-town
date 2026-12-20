import { expect } from "vitest"
import { BoardGame, columnOf, type Position, rowOf, type Rules, SIDE } from "../../src/sim/boardGame"

// What the tests of chess and checkers share.

/** The number of a square from its name: a letter for the column and a digit for the row. */
export const square = (name: string) => "abcdefgh".indexOf(name[0]!) + (Number(name[1]) - 1) * SIDE
export const nameOf = (number: number) => "abcdefgh"[columnOf(number)]! + (rowOf(number) + 1)

/** Plays moves such as "e2e4" from the start. Fails on a move that isn't allowed. */
export function play<Kind extends string, P extends Position<Kind>>(rules: Rules<P>, moves: string) {
  const game = new BoardGame<Kind, P>(rules, 0)
  for (const move of moves.split(" ").filter(Boolean)) {
    const [from, to] = [square(move.slice(0, 2)), square(move.slice(2))]
    expect(game.movesFrom(from), move).toContain(to)
    game.move({ from, to })
  }
  return game
}

/**
 * Counts every way the game can go within a number of turns. Others have published these counts for both games,
 * and a mistake in how pieces go or capture would change them. A chain of captures is one turn.
 */
export function countGames<P extends Position<string>>(rules: Rules<P>, position: P, turns: number): number {
  if (turns === 0) return 1
  let count = 0
  for (const [from, targets] of rules.moves(position).entries())
    for (const to of targets) {
      const next = rules.after(position, from, to)
      count += countGames(rules, next, next.turn === position.turn ? turns : turns - 1)
    }
  return count
}
