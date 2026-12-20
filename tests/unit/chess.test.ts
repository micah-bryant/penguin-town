import { expect, test } from "vitest"
import { CHESS, type ChessKind, type ChessPosition, chessWinner, isCheck } from "../../src/sim/chess"
import { countGames, nameOf, play, square } from "./boards"

const KINDS: Record<string, ChessKind> = { p: "pawn", n: "knight", b: "bishop", r: "rook", q: "queen", k: "king" }

/** Sets up the board from the usual notation: rows from the top, capitals for the player below, digits for gaps. */
function setUp(rows: string, untouched = ""): ChessPosition {
  const squares = rows
    .split("/")
    .toReversed()
    .flatMap((row) =>
      Array.from(row).flatMap((letter) => {
        const kind = KINDS[letter.toLowerCase()]
        if (!kind) return Array.from<undefined>({ length: Number(letter) })
        return { kind, player: letter === letter.toLowerCase() ? (1 as const) : (0 as const) }
      }),
    )
  return { squares, turn: 0, untouched: new Set(untouched.split(" ").filter(Boolean).map(square)) }
}
const targets = (position: ChessPosition, from: string) =>
  CHESS.moves(position)[square(from)]!.map(nameOf).toSorted().join(" ")

// From https://www.chessprogramming.org/Perft_Results. The second has castling, the third pawns that pass each other.
test.each([
  ["the start", CHESS.start(0), 3, 8902],
  [
    "a busy middle game",
    setUp("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R", "a1 e1 h1 a8 e8 h8"),
    3,
    97862,
  ],
  ["an end game", setUp("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8"), 4, 43238],
])("as many games are possible as others have counted, from %s", (_, position, turns, games) => {
  expect(countGames(CHESS, position, turns)).toBe(games)
})

test("a king in check without a way out has lost", () => {
  const game = play<ChessKind, ChessPosition>(CHESS, "f2f3 e7e5 g2g4 d8h4")
  expect(game.isOver).toBe(true)
  expect(chessWinner(game.position)).toBe(1)
  game.undo()
  expect(game.isOver).toBe(false)
})

test("without check, a player who can't move has a draw", () => {
  const position = { ...setUp("7k/5Q2/6K1/8/8/8/8/8"), turn: 1 as const }
  expect(CHESS.moves(position).flat()).toEqual([])
  expect(chessWinner(position)).toBeUndefined()
})

test.each([
  ["two kings", "7k/8/8/8/8/8/8/K7", true],
  ["one bishop", "7k/8/8/8/8/8/8/KB6", true],
  ["one knight", "7k/8/8/8/8/8/8/KN6", true],
  ["one rook", "7k/8/8/8/8/8/8/KR6", false],
  ["one queen", "6k1/8/8/8/8/8/8/KQ6", false],
  ["one pawn", "7k/8/8/8/8/8/P7/K7", false],
  ["two knights", "7k/8/8/8/8/8/8/KNN5", false],
])("the game ends when nobody can win: %s", (_, rows, isDrawn) => {
  expect(CHESS.moves(setUp(rows)).flat().length === 0).toBe(isDrawn)
})

test("capturing the last piece that could win is a draw, even if it gives check", () => {
  const end = CHESS.after(setUp("8/7k/8/8/4p3/8/8/KB6"), square("b1"), square("e4"))
  expect(isCheck(end)).toBe(true)
  expect(CHESS.moves(end).flat()).toEqual([])
  expect(chessWinner(end)).toBeUndefined()
})

test.each([
  [0, "a7", "a8"],
  [1, "b2", "b1"],
] as const)("a pawn that gets across becomes a queen: player %i", (player, from, to) => {
  const { squares } = CHESS.after(setUp("7k/P7/8/8/8/8/1p6/7K"), square(from), square(to))
  expect(squares[square(to)]).toEqual({ player, kind: "queen" })
})

test("both players can castle in a game, the king and the rook together", () => {
  const moves = "e2e4 e7e5 g1f3 b8c6 f1c4 f8c5 e1g1 d7d6 d2d3 c8e6 h2h3 d8d7 b1c3 e8c8"
  const { squares } = play<ChessKind, ChessPosition>(CHESS, moves).position
  const row = (start: string) => squares.slice(square(start), square(start) + 8).map((piece) => piece?.kind ?? "")
  expect(row("a1")).toEqual(["rook", "", "bishop", "queen", "", "rook", "king", ""])
  expect(row("a8")).toEqual(["", "", "king", "rook", "", "", "knight", "rook"])
})

test("a king that could castle can't once its rook has moved or is gone", () => {
  const back = play<ChessKind, ChessPosition>(CHESS, "e2e4 e7e5 g1f3 g8f6 f1c4 a7a6 h1g1 a6a5 g1h1 a5a4")
  expect(targets(back.position, "e1")).toBe("e2 f1")
  const captured = CHESS.after(setUp("4k3/8/8/8/8/8/6b1/R3K2R", "a1 e1 h1"), square("g2"), square("h1"))
  expect(targets({ ...captured, turn: 0 }, "e1")).toBe("c1 d1 d2 e2 f1 f2")
})

test.each([
  ["free to go", "4k3/8/8/8/8/8/8/R3K2R", "c1 d1 d2 e2 f1 f2 g1"],
  ["through an attacked square", "4kr2/8/8/8/8/8/8/R3K2R", "c1 d1 d2 e2"],
  ["in check", "4k3/8/8/8/4r3/8/8/R3K2R", "d1 d2 f1 f2"],
  ["with a piece between", "4k3/8/8/8/8/8/8/RN2K2R", "d1 d2 e2 f1 f2 g1"],
])("where a king can go that hasn't moved yet: %s", (_, rows, expected) => {
  expect(targets(setUp(rows, "a1 e1 h1"), "e1")).toBe(expected)
})
