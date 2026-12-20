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

export function tileIndex(x: number, z: number): number {
  return z * GRID_SIZE + x
}

export function* tilesUnder({ x, z }: Spot, { width, depth }: Size): Generator<number> {
  for (let dz = 0; dz < depth; dz++) {
    for (let dx = 0; dx < width; dx++) yield tileIndex(x + dx, z + dz)
  }
}
