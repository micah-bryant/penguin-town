/** Which of the two players. */
export type Player = 0 | 1

export const other = (player: Player): Player => (player === 0 ? 1 : 0)

/** What every table game can do, so that they can share their buttons. */
export interface TableGame {
  /** Who moves next. */
  readonly turn: Player
  readonly isOver: boolean
  readonly canUndo: boolean
  undo(): void
}
