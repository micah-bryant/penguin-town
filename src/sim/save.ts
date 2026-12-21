import { catalogEntry, OBJECT_TYPES, type ObjectType } from "./catalog"
import { GRID_SIZE, nearestSpot, type Point, type Rotation, type Spot, suits, tilesUnder } from "./grid"

/** Raise this when the island changes so that older saves have to be brought up to date, or can't be read. */
const VERSION = 4
/**
 * Saves from before the island was lowered to the sea. Land then stopped further from the sea, so a Lighthouse or Surf
 * Shop that touched the coast may now be a tile inland, and the Dock and the Cove were 4 by 3 and stood wholly on land.
 */
const BEFORE_THE_BEACHES = 3
/** How many tiles wide and deep the Dock and the Cove were then, unturned. */
const OLD_SIZE = { width: 4, depth: 3 }
/** Far above any real save: a completely full island is under 100 KB. */
export const MAX_SAVE_BYTES = 500_000

export interface SavedObject extends Readonly<Spot> {
  readonly type: ObjectType
}

/** Thrown when a save can't be used. The player sees the message as it is written. */
export class SaveError extends Error {}

export function writeSave(placed: Iterable<SavedObject>): string {
  const objects = Array.from(placed, ({ type, x, z, rotation }) => ({ type, x, z, rotation }))
  return JSON.stringify({ version: VERSION, objects })
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null
}

function isWhole(value: unknown, min: number, max: number): value is number {
  return Number.isInteger(value) && (value as number) >= min && (value as number) <= max
}

const damaged = () => new SaveError("This save file is damaged: it has a building that doesn't make sense.")

function readObject(value: unknown): SavedObject {
  if (!isRecord(value)) throw damaged()
  const { x, z, rotation } = value
  const type = OBJECT_TYPES.find((known) => known === value.type)
  if (!type || !isWhole(x, 0, GRID_SIZE - 1) || !isWhole(z, 0, GRID_SIZE - 1)) throw damaged()
  if (!isWhole(rotation, 0, 3)) throw damaged()
  return { type, x, z, rotation: rotation as Rotation }
}

/** The tiles taken so far, to place one object after another. */
class Tiles {
  readonly #taken = new Set<number>()

  fits(type: ObjectType, spot: Spot): boolean {
    if (!suits(type, spot)) return false
    for (const tile of tilesUnder(type, spot)) if (this.#taken.has(tile)) return false
    return true
  }

  take(object: SavedObject) {
    for (const tile of tilesUnder(object.type, object)) this.#taken.add(tile)
  }
}

/** Checks that every object suits its ground, with no two on one tile, and returns the tiles they take. */
function checkFits(objects: SavedObject[]): Tiles {
  const tiles = new Tiles()
  for (const object of objects) {
    if (!tiles.fits(object.type, object)) throw damaged()
    tiles.take(object)
  }
  return tiles
}

/** What an older save may have where it no longer fits: what stands by the sea or on the shore. */
const mayHaveMoved = (type: ObjectType) => ["coast", "shore"].includes(catalogEntry(type).at ?? "")

/** The middle of something as it stood in an older save, in tiles. */
function oldMiddleOf({ type, x, z, rotation }: SavedObject): Point {
  const { width, depth } = catalogEntry(type).at === "shore" ? OLD_SIZE : catalogEntry(type)
  const [across, deep] = rotation % 2 === 0 ? [width, depth] : [depth, width]
  return { x: x + across / 2, z: z + deep / 2 }
}

/**
 * Brings an island from before the beaches up to date. What stands by the sea or on the shore stays if it still fits.
 * The rest of it then goes to the nearest spot where it fits, turned the same way, or turned to face the sea if it
 * stands on the shore, and is left out if there is none. Only these may move; anything else must still fit.
 */
function refit(objects: SavedObject[]): SavedObject[] {
  const refitted = objects.filter(({ type }) => !mayHaveMoved(type))
  const tiles = checkFits(refitted)
  const place = (object: SavedObject) => {
    tiles.take(object)
    refitted.push(object)
  }
  // Those that still fit go first, so that one that has to move can't push them out.
  const misplaced: SavedObject[] = []
  for (const object of objects.filter(({ type }) => mayHaveMoved(type))) {
    if (tiles.fits(object.type, object)) place(object)
    else misplaced.push(object)
  }
  for (const object of misplaced) {
    const { type, rotation } = object
    const turned = catalogEntry(type).at === "shore" ? undefined : rotation
    const spot = nearestSpot(type, oldMiddleOf(object), (each) => tiles.fits(type, each), { rotation: turned })
    if (spot) place({ type, x: spot.x, z: spot.z, rotation: spot.rotation })
  }
  return refitted
}

/**
 * Reads a save that could contain anything at all. Throws a SaveError unless every part is valid. An island saved
 * before the beaches is brought up to date.
 */
export function readSave(text: string): SavedObject[] {
  let data: unknown
  try {
    data = JSON.parse(text)
  } catch {
    throw new SaveError("This isn't a Penguin Town save file.")
  }
  if (!isRecord(data) || !Array.isArray(data.objects)) throw new SaveError("This isn't a Penguin Town save file.")
  if (data.version !== VERSION && data.version !== BEFORE_THE_BEACHES) {
    throw new SaveError("This save file is from a different version of the game.")
  }
  const objects = data.objects.map(readObject)
  const landmarks = objects.map(({ type }) => type).filter((type) => catalogEntry(type).unique)
  if (new Set(landmarks).size < landmarks.length) {
    throw new SaveError("This save file is damaged: it has a building twice that there can only be one of.")
  }
  if (data.version === BEFORE_THE_BEACHES) return refit(objects)
  checkFits(objects)
  return objects
}
