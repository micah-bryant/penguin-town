import { expect, test } from "vitest"
import { readMessage, respond, writeMessage } from "../../src/pair/messages"

const isColumn = (value: unknown): value is number => Number.isInteger(value)

test("what one phone writes, the other reads the same", () => {
  for (const message of [
    { kind: "new", round: 1, first: 0 },
    { kind: "new", round: 7, first: 1 },
    { kind: "move", round: 2, move: 3 },
  ] as const)
    expect(readMessage(writeMessage(message), isColumn)).toEqual(message)
})

test.each([
  ["not text", 5],
  ["not JSON", "{kind"],
  ["not an object", "3"],
  ["null", "null"],
  ["an unknown kind", '{"kind":"win","round":1}'],
  ["no round", '{"kind":"new","first":0}'],
  ["round 0", '{"kind":"new","round":0,"first":0}'],
  ["a round that isn't whole", '{"kind":"new","round":1.5,"first":0}'],
  ["a third player", '{"kind":"new","round":1,"first":2}'],
  ["a move that isn't one", '{"kind":"move","round":1,"move":"4"}'],
  ["far too long", `{"kind":"move","round":1,"move":1,"x":"${"a".repeat(2000)}"}`],
])("a message with %s is left out", (_, data) => {
  expect(readMessage(data, isColumn)).toBeUndefined()
})

test.each([
  ["begins a new game the other phone started", { kind: "new", round: 3, first: 1 }, 2, false, "begin"],
  ["leaves out a new game both started at once", { kind: "new", round: 3, first: 1 }, 3, false, "ignore"],
  ["leaves out an older new game", { kind: "new", round: 2, first: 0 }, 3, true, "ignore"],
  ["makes the other phone's move", { kind: "move", round: 3, move: 4 }, 3, false, "move"],
  ["leaves out a move made on this phone's turn", { kind: "move", round: 3, move: 4 }, 3, true, "ignore"],
  ["leaves out a move from the game before", { kind: "move", round: 2, move: 4 }, 3, false, "ignore"],
] as const)("a phone %s", (_, message, round, isMyTurn, response) => {
  expect(respond(message, round, isMyTurn)).toBe(response)
})
