import { expect, test } from "vitest"
import { readMessage, writeMessage } from "../../src/pair/messages"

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
