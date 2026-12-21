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
  // A little more in the south-west, below the beach, so that the shore there runs nearly east-west: the Dock's place.
  const dockShore = 0.03 * Math.exp(45 * (Math.cos(angle - 2.4) - 1))
  return oval * (1 + bays + dockShore)
}

/** The height of the sea. The snow is at 0, so the island stands just out of the water, with beaches all round. */
export const SEA_LEVEL = -0.3

/** How far tiles on land stay inside the edge of the snow. */
const SHORE = 0.15
/**
 * How far beyond the edge of the snow tiles of the sea start. The beach is under the water by then, as the coast in
 * src/render/island.ts draws it, so they are in the water all over.
 */
const SEA_START = 0.5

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
const SEA = tilesWhere((beyond) => beyond > SEA_START)

export const isOnMap = (x: number, z: number) => x >= 0 && z >= 0 && x < GRID_SIZE && z < GRID_SIZE

export function isLand(x: number, z: number): boolean {
  return isOnMap(x, z) && LAND[tileIndex(x, z)]!
}

export function isSea(x: number, z: number): boolean {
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

/**
 * Which way along a tile's row or column something at a spot faces, and where its back and front rows are that way.
 * Unturned, its front faces +z; each quarter turn takes it round to +x, -z and -x.
 */
function rowsOf({ x, z, rotation }: Spot, { width, depth }: Size, tileX: number, tileZ: number) {
  const [along, back, front] = [
    [tileZ, z, z + depth - 1],
    [tileX, x, x + width - 1],
    [tileZ, z + depth - 1, z],
    [tileX, x + width - 1, x],
  ][rotation]!
  return { isBack: along === back, isFront: along === front }
}

/**
 * Whether the ground suits it: all on land and touching the coast if it belongs there, all in the sea if it floats,
 * or on the shore, with its back row on land and its front row in the sea. The rows between can be anything.
 */
export function suits(type: ObjectType, spot: Spot): boolean {
  const size = footprint(type, spot.rotation)
  const { at } = catalogEntry(type)
  let coast = false
  for (let z = spot.z; z < spot.z + size.depth; z++) {
    for (let x = spot.x; x < spot.x + size.width; x++) {
      if (at === "shore") {
        const { isBack, isFront } = rowsOf(spot, size, x, z)
        if ((isBack && !isLand(x, z)) || (isFront && !isSea(x, z))) return false
      } else if (!(at === "sea" ? isSea : isLand)(x, z)) return false
      else coast ||= isCoast(x, z)
    }
  }
  return coast || at !== "coast"
}

/** Every spot where the ground suits each type, with its middle, worked out once for each. */
const suitingSpots = new Map<ObjectType, readonly { spot: Spot; middle: Point }[]>()

function suitingSpotsOf(type: ObjectType) {
  let spots = suitingSpots.get(type)
  if (!spots) {
    spots = ([0, 1, 2, 3] as const).flatMap((rotation) => {
      const { width, depth } = footprint(type, rotation)
      return Array.from({ length: (GRID_SIZE - depth + 1) * (GRID_SIZE - width + 1) }, (_, i) => ({
        x: i % (GRID_SIZE - width + 1),
        z: Math.floor(i / (GRID_SIZE - width + 1)),
        rotation,
      }))
        .filter((spot) => suits(type, spot))
        .map((spot) => ({ spot, middle: middleOf(type, spot) }))
    })
    suitingSpots.set(type, spots)
  }
  return spots
}

/** Every spot where the ground suits it. */
export function spotsThatSuit(type: ObjectType): Spot[] {
  return suitingSpotsOf(type).map(({ spot }) => spot)
}

/** The middle of what stands at a spot, in tiles. */
export function middleOf(type: ObjectType, spot: Spot): Point {
  const { width, depth } = footprint(type, spot.rotation)
  return { x: spot.x + width / 2, z: spot.z + depth / 2 }
}

/**
 * Of the spots where the ground suits it and that pass `fits`, such as being free, the one whose middle is nearest a
 * point, if any is nearer than `reach` tiles. Only spots turned to `rotation` count, when it is given.
 */
export function nearestSpot(
  type: ObjectType,
  point: Point,
  fits: (spot: Spot) => boolean,
  { reach = Infinity, rotation }: { reach?: number; rotation?: Rotation } = {},
): Spot | undefined {
  let nearest: Spot | undefined
  let nearestDistance = reach
  for (const { spot, middle } of suitingSpotsOf(type)) {
    if (rotation !== undefined && spot.rotation !== rotation) continue
    const distance = Math.hypot(middle.x - point.x, middle.z - point.z)
    if (distance < nearestDistance && fits(spot)) {
      nearest = spot
      nearestDistance = distance
    }
  }
  return nearest
}

/** How near the pointer, in tiles, a shore spot's middle must be to snap there. */
export const SHORE_REACH = 6

/** The first tile of a row of `size` tiles, centered on `value` as closely as possible and kept on the map. */
function snap(value: number, size: number): number {
  return Math.min(Math.max(Math.round(value - size / 2), 0), GRID_SIZE - size)
}

/**
 * Where something aimed at a point would go, turned as given, and whether it `fits` there: its footprint centered on
 * the point, snapped to tiles and kept on the map. Something that stands on the shore turns its front to the sea
 * instead, and slides to the nearest spot where it fits, if one is near.
 */
export function spotAimedAt(
  type: ObjectType,
  rotation: Rotation,
  point: Point,
  fits: (spot: Spot) => boolean,
): { spot: Spot; allowed: boolean } {
  const onShore = catalogEntry(type).at === "shore" && nearestSpot(type, point, fits, { reach: SHORE_REACH })
  if (onShore) return { spot: onShore, allowed: true }
  const { width, depth } = footprint(type, rotation)
  const spot = { x: snap(point.x, width), z: snap(point.z, depth), rotation }
  return { spot, allowed: fits(spot) }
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
