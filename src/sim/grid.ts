import { catalogEntry, type ObjectType } from "./catalog"

/** The island is a square of GRID_SIZE x GRID_SIZE tiles; one tile is one world unit. */
export const GRID_SIZE = 32

/** Quarter turns. */
export type Rotation = 0 | 1 | 2 | 3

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

export function fitsOnIsland({ x, z }: Spot, { width, depth }: Size): boolean {
  return x >= 0 && z >= 0 && x + width <= GRID_SIZE && z + depth <= GRID_SIZE
}

interface Tile {
  x: number
  z: number
}

/** The tiles from one to another, each sharing a side with the one before. Includes both ends. */
export function* tilesBetween(from: Tile, to: Tile): Generator<Tile> {
  const across = Math.abs(to.x - from.x)
  const along = Math.abs(to.z - from.z)
  let { x, z } = from
  yield { x, z }
  for (let dx = 0, dz = 0; dx < across || dz < along; ) {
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

export function* tilesUnder({ x, z }: Spot, { width, depth }: Size): Generator<number> {
  for (let dz = 0; dz < depth; dz++) {
    for (let dx = 0; dx < width; dx++) yield tileIndex(x + dx, z + dz)
  }
}
