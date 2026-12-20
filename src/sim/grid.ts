import { catalogEntry, type ObjectType } from "./catalog"

/** The map is GRID_SIZE x GRID_SIZE tiles with the island in the middle; one tile is one world unit. */
export const GRID_SIZE = 46

/** Distance from the middle of the island to the edge of the snow, in a direction. */
export function coastRadius(angle: number): number {
  // A wide oval with bays and headlands, about where the island of the original game has them.
  const oval = 1 / Math.hypot(Math.cos(angle) / 20, Math.sin(angle) / 17)
  const bays =
    0.055 * Math.sin(2 * angle + 0.9) +
    0.07 * Math.sin(3 * angle - 2.6) +
    0.05 * Math.sin(5 * angle + 2.1) +
    0.018 * Math.sin(11 * angle)
  return oval * (1 + bays)
}

/** How far tiles on land stay from the edge of the snow. */
const SHORE = 0.5
/** How far the slope down to the water reaches beyond the snow. */
const SLOPE = 1.3

/** For every tile, whether all four corners pass a test of how far they are beyond the edge of the snow. */
function tilesWhere(passes: (beyond: number) => boolean): boolean[] {
  return Array.from({ length: GRID_SIZE * GRID_SIZE }, (_, index) => {
    const x = (index % GRID_SIZE) - GRID_SIZE / 2
    const z = Math.floor(index / GRID_SIZE) - GRID_SIZE / 2
    return [
      [x, z],
      [x + 1, z],
      [x, z + 1],
      [x + 1, z + 1],
    ].every(([cornerX, cornerZ]) =>
      passes(Math.hypot(cornerX!, cornerZ!) - coastRadius(Math.atan2(cornerZ!, cornerX!))),
    )
  })
}

const LAND = tilesWhere((beyond) => beyond < -SHORE)
const SEA = tilesWhere((beyond) => beyond > SLOPE)

const isOnMap = (x: number, z: number) => x >= 0 && z >= 0 && x < GRID_SIZE && z < GRID_SIZE

export function isLand(x: number, z: number): boolean {
  return isOnMap(x, z) && LAND[tileIndex(x, z)]!
}

function isSea(x: number, z: number): boolean {
  return isOnMap(x, z) && SEA[tileIndex(x, z)]!
}

/** Quarter turns. */
export type Rotation = 0 | 1 | 2 | 3

/** A place on the map, in tiles. Can be a fraction, such as where the pointer is. */
export interface Point {
  x: number
  z: number
}

/** Where something stands: its lowest-numbered corner tile, and which way it's turned. */
export interface Spot {
  x: number
  z: number
  rotation: Rotation
}

export interface Size {
  width: number
  depth: number
}

export function turn(rotation: Rotation): Rotation {
  return ((rotation + 1) % 4) as Rotation
}

/** Tiles covered along x and z once turned. */
export function footprint(type: ObjectType, rotation: Rotation): Size {
  const { width, depth } = catalogEntry(type)
  return rotation % 2 === 0 ? { width, depth } : { width: depth, depth: width }
}

/** How many tiles in from the edge still count as the coast. */
const COAST_DEPTH = 2

function isCoast(x: number, z: number): boolean {
  for (let dz = -COAST_DEPTH; dz <= COAST_DEPTH; dz++) {
    for (let dx = -COAST_DEPTH; dx <= COAST_DEPTH; dx++) if (!isLand(x + dx, z + dz)) return true
  }
  return false
}

/** Whether the ground suits it: all on land and touching the coast if it belongs there, or all in the sea if it floats. */
export function suits(type: ObjectType, spot: Spot): boolean {
  const { width, depth } = footprint(type, spot.rotation)
  const { at } = catalogEntry(type)
  const fits = at === "sea" ? isSea : isLand
  let coast = false
  for (let z = spot.z; z < spot.z + depth; z++) {
    for (let x = spot.x; x < spot.x + width; x++) {
      if (!fits(x, z)) return false
      coast ||= isCoast(x, z)
    }
  }
  return coast || at !== "coast"
}

/** The tiles from one to another, each sharing a side with the one before. Includes both ends. */
export function* tilesBetween(from: Point, to: Point): Generator<Point> {
  const across = Math.abs(to.x - from.x)
  const along = Math.abs(to.z - from.z)
  let { x, z } = from
  yield { x, z }
  for (let dx = 0, dz = 0; dx < across || dz < along;) {
    // Step along whichever direction is further behind the straight line.
    if ((dx + 0.5) * along < (dz + 0.5) * across) {
      x += Math.sign(to.x - from.x)
      dx++
    } else {
      z += Math.sign(to.z - from.z)
      dz++
    }
    yield { x, z }
  }
}

export function tileIndex(x: number, z: number): number {
  return z * GRID_SIZE + x
}

/** The index (see tileIndex) of every tile an object covers. */
export function* tilesUnder(type: ObjectType, { x, z, rotation }: Spot): Generator<number> {
  const { width, depth } = footprint(type, rotation)
  for (let dz = 0; dz < depth; dz++) {
    for (let dx = 0; dx < width; dx++) yield tileIndex(x + dx, z + dz)
  }
}
