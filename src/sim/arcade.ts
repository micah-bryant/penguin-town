export type Key = "left" | "right" | "up" | "down" | "fire"

/** What every arcade machine can do. Places are in the machine's own units, from the top left of its screen. */
export interface ArcadeGame {
  readonly level: number
  readonly score: number
  readonly isOver: boolean
  /** Lets time pass while the player holds some keys. */
  advance(seconds: number, held: ReadonlySet<Key>): void
  /** A key goes down. */
  press(key: Key): void
}

/** Something with a size, at its middle. */
export interface Box {
  x: number
  y: number
  width: number
  height: number
}

export const touches = (a: Box, b: Box) =>
  Math.abs(a.x - b.x) * 2 < a.width + b.width && Math.abs(a.y - b.y) * 2 < a.height + b.height
