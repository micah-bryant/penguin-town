// Places on the island are given as x to the east and z to the south of its middle, in tiles: a penguin's step.

/** How much further out the coast is because of a smooth headland: `out` in its middle, and narrower the more `narrow`. */
const headland = (angle: number, middle: number, out: number, narrow: number) =>
  out * Math.exp(narrow * (Math.cos(angle - middle) - 1))

/**
 * Bays, below 0, and points of land: where each is, in degrees round the island from the east by the south, how many
 * tiles it reaches in or out, and how narrow it is.
 */
const BAYS_AND_POINTS = [
  [11, 0.5, 300], // under the Surf Shop
  [48, 1.7, 60], // the forest's corner
  [77, -1.7, 160],
  [97, 1.5, 120], // behind the igloos
  [116, -1.8, 320], // east of the Dock
  [149, 1.5, 130],
  [154, 4.45, 950], // where the gangway of the Pirate Ship ends
  [163, -1.2, 260],
  [178, 2, 160], // the Lighthouse's point, between two bays
  [194, -3, 230],
  [205, 1.6, 300],
  [218, -3.3, 330], // behind Sled Mountain
  [227, 2, 200],
  [242, -1.6, 330],
  [252, 1.6, 260],
  [271, -1.1, 200], // behind the stadium
  [308, 1.7, 150],
  [328, -4, 190], // between the Mine Shack and the Skate Park
  [357, -2.2, 260],
] as const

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
  // Small unevenness all along it.
  const rough = 0.11 * Math.sin(17 * angle + 3) + 0.09 * Math.sin(29 * angle)
  let shaped = oval * (1 + bays + headlands) + rough
  for (const [degrees, out, narrow] of BAYS_AND_POINTS)
    shaped += headland(angle, (degrees * Math.PI) / 180, out, narrow)
  return shaped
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
