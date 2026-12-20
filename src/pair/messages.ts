import type { Player } from "../sim/tableGame"

// What two phones playing a table game tell each other. Each game they play together is a round: a move only counts in
// the round it was made in, so that one made just as the other phone started a new game is left out on both.

export type Message<Move> = { kind: "new"; round: number; first: Player } | { kind: "move"; round: number; move: Move }

/**
 * What a phone does with a message: begins the new game, makes the other phone's move, or leaves it out. `round` is
 * how many games the phones have started together.
 */
export function respond<Move>(message: Message<Move>, round: number, isMyTurn: boolean): "begin" | "move" | "ignore" {
  if (message.kind === "new") return message.round > round ? "begin" : "ignore" // both pressed New game at once
  return message.round === round && !isMyTurn ? "move" : "ignore"
}

export const writeMessage = <Move>(message: Message<Move>) => JSON.stringify(message)

const isRound = (value: unknown) => Number.isInteger(value) && (value as number) > 0

/** Reads what the other phone sent. It could contain anything, so it is checked, and anything else is left out. */
export function readMessage<Move>(data: unknown, isMove: (value: unknown) => value is Move): Message<Move> | undefined {
  if (typeof data !== "string" || data.length > 1000) return undefined
  let message: unknown
  try {
    message = JSON.parse(data)
  } catch {
    return undefined
  }
  if (typeof message !== "object" || message === null) return undefined
  const { kind, round, first, move } = message as Record<string, unknown>
  if (!isRound(round)) return undefined
  if (kind === "new" && (first === 0 || first === 1)) return { kind, round: round as number, first }
  if (kind === "move" && isMove(move)) return { kind, round: round as number, move }
  return undefined
}
