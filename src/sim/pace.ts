/**
 * How fast penguins get about, in tiles a second. Each has a place of its own within these, so that no two walk quite alike.
 * Plain numbers, tuned by eye.
 */
const PACES = {
  /** Where it is quiet. */
  stroll: [0.6, 0.8],
  walk: [0.7, 1.1],
  /** For whoever is in a hurry, or can't wait to get there. */
  run: [1.7, 2.1],
} satisfies Record<string, readonly [slowest: number, fastest: number]>

export type Pace = keyof typeof PACES

/** How fast somebody goes at a pace, who is as `brisk` as that, 0 to 1. */
export function speedAt(pace: Pace, brisk: number): number {
  const [slowest, fastest] = PACES[pace]
  return slowest + (fastest - slowest) * brisk
}
