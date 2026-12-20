import { catalogEntry, OBJECT_TYPES, type ObjectType } from "./catalog"
import { type Level, MAX_COINS } from "./economy"
import { GRID_SIZE, type Rotation, type Spot, suits, tilesUnder } from "./grid"

/** Raise this when older saves stop being valid. Version 2 brought a new coastline and buildings there can only be one of. */
const VERSION = 2
/** Far above any real save: a completely full island is under 100 KB. */
export const MAX_SAVE_BYTES = 500_000

export interface SavedObject extends Readonly<Spot> {
  readonly type: ObjectType
  readonly level: Level
}

export interface SavedIsland {
  readonly coins: number
  readonly objects: readonly SavedObject[]
}

/** Thrown when a save can't be used. The player sees the message as it is written. */
export class SaveError extends Error {}

export function writeSave(island: { coins: number; objects: Iterable<SavedObject> }): string {
  const objects = Array.from(island.objects, ({ type, x, z, rotation, level }) => ({ type, x, z, rotation, level }))
  return JSON.stringify({ version: VERSION, coins: island.coins, objects })
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null
}

function isWhole(value: unknown, min: number, max: number): value is number {
  return Number.isInteger(value) && (value as number) >= min && (value as number) <= max
}

function readObject(value: unknown, taken: Set<number>): SavedObject {
  const damaged = new SaveError("This save file is damaged: it has a building that doesn't make sense.")
  if (!isRecord(value)) throw damaged
  const { x, z, rotation, level } = value
  const type = OBJECT_TYPES.find((known) => known === value.type)
  if (!type || !isWhole(x, 0, GRID_SIZE - 1) || !isWhole(z, 0, GRID_SIZE - 1)) throw damaged
  if (!isWhole(rotation, 0, 3) || !isWhole(level, 1, catalogEntry(type).kind === "building" ? 3 : 1)) throw damaged

  const object = { type, x, z, rotation: rotation as Rotation, level: level as Level }
  if (!suits(type, object)) throw damaged
  for (const tile of tilesUnder(type, object)) {
    if (taken.has(tile)) throw damaged
    taken.add(tile)
  }
  return object
}

/** Reads a save that could contain anything at all. Throws a SaveError unless every part is valid. */
export function readSave(text: string): SavedIsland {
  let data: unknown
  try {
    data = JSON.parse(text)
  } catch {
    throw new SaveError("This isn't a Penguin Tycoon save file.")
  }
  if (!isRecord(data) || !Array.isArray(data.objects)) throw new SaveError("This isn't a Penguin Tycoon save file.")
  if (data.version !== VERSION) throw new SaveError("This save file is from a different version of the game.")
  const { coins } = data
  if (typeof coins !== "number" || !(coins >= 0 && coins <= MAX_COINS)) {
    throw new SaveError("This save file is damaged: its coins don't make sense.")
  }
  const taken = new Set<number>()
  const objects = data.objects.map((object) => readObject(object, taken))
  const landmarks = objects.map(({ type }) => type).filter((type) => catalogEntry(type).unique)
  if (new Set(landmarks).size < landmarks.length) {
    throw new SaveError("This save file is damaged: it has a building twice that there can only be one of.")
  }
  return { coins, objects }
}
