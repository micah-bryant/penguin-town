// Places on the island are given as x to the east and z to the south of its middle, in tiles: a penguin's step.

/** How much further out the coast is because of a smooth headland: `out` in its middle, and narrower the more `narrow`. */
const headland = (angle: number, middle: number, out: number, narrow: number) =>
  out * Math.exp(narrow * (Math.cos(angle - middle) - 1))

/** Distance from the middle of the island to the edge of the snow, in a direction. */
export function coastRadius(angle: number): number {
  // A wide oval with bays and headlands.
  const oval = 1 / Math.hypot(Math.cos(angle) / 32.2, Math.sin(angle) / 27.4)
  const bays =
    0.055 * Math.sin(2 * angle + 0.9) +
    0.07 * Math.sin(3 * angle - 2.6) +
    0.05 * Math.sin(5 * angle + 2.1) +
    0.018 * Math.sin(11 * angle)
  // It swells out under the Dock in the south-west, the forest in the south-east, the Skate Park in the north-east and
  // the stadium in the north, and in the east. The Cove is the bite taken out of the eastern swell, so an arm of land
  // reaches past it on both sides.
  const headlands =
    headland(angle, 2.23, 0.09, 60) +
    headland(angle, 0.97, 0.085, 22) +
    headland(angle, 0.36, 0.34, 30) -
    headland(angle, 0.32, 0.1, 250) +
    headland(angle, -0.36, 0.197, 16) +
    headland(angle, -1.74, 0.045, 45)
  return oval * (1 + bays + headlands)
}

/** The height of the sea. The snow is at 0, so the island stands just out of the water, with a low shore all round. */
export const SEA_LEVEL = -0.3

/** Cross-section of the shore: how far beyond the edge of the snow, and how high. It goes under the water 0.4 out. */
export const BEACH = [
  [0, 0],
  [0.12, -0.03],
  [0.4, SEA_LEVEL],
  [0.9, SEA_LEVEL - 0.4],
] as const

/** How far a point is beyond the edge of the snow; negative on the snow. */
export const beyondSnow = (x: number, z: number) => Math.hypot(x, z) - coastRadius(Math.atan2(z, x))
