import { catalogEntry, type ObjectType } from "./catalog"
import { GRID_SIZE, type Point, type Rotation, type Spot, suits, tileIndex, tilesUnder } from "./grid"
import type { SavedObject } from "./save"

export interface PlacedObject extends SavedObject {
  readonly id: number
}

/** The whole game state: what stands where. The only place where that can change. */
export class Island {
  readonly #objects = new Map<number, PlacedObject>()
  /** Which object covers each tile. */
  readonly #tiles = Array.from<number | undefined>({ length: GRID_SIZE * GRID_SIZE })
  readonly #listeners: (() => void)[] = []
  #nextId = 1

  get objects(): Iterable<PlacedObject> {
    return this.#objects.values()
  }

  /** Called when something is built, moved or removed. */
  onChange(listener: () => void) {
    this.#listeners.push(listener)
  }

  get(id: number): PlacedObject | undefined {
    return this.#objects.get(id)
  }

  objectAt(x: number, z: number): PlacedObject | undefined {
    const id = this.#tiles[tileIndex(x, z)]
    return id === undefined ? undefined : this.#objects.get(id)
  }

  /** Whether it fits there. When moving an object, pass its id so its own tiles don't count as taken. */
  canPlace(type: ObjectType, spot: Spot, movingId?: number): boolean {
    if (!suits(type, spot)) return false
    for (const tile of tilesUnder(type, spot)) {
      const occupant = this.#tiles[tile]
      if (occupant !== undefined && occupant !== movingId) return false
    }
    return true
  }

  /** True when there can only be one, and it already stands. */
  isTaken(type: ObjectType): boolean {
    if (!catalogEntry(type).unique) return false
    for (const object of this.#objects.values()) if (object.type === type) return true
    return false
  }

  place(type: ObjectType, spot: Spot): boolean {
    return this.placeEach(type, [spot], spot.rotation)
  }

  /** Places one on each tile where it fits, as a path is painted, and tells listeners once. True if any was placed. */
  placeEach(type: ObjectType, tiles: Iterable<Point>, rotation: Rotation): boolean {
    let placed = false
    for (const { x, z } of tiles) {
      const spot = { x, z, rotation }
      if (this.isTaken(type) || !this.canPlace(type, spot)) continue
      this.#put({ id: this.#nextId++, type, ...spot })
      placed = true
    }
    if (placed) this.#changed()
    return placed
  }

  move(id: number, spot: Spot): boolean {
    const object = this.#objects.get(id)
    if (!object || !this.canPlace(object.type, spot, id)) return false
    this.#cover(object, undefined)
    this.#put({ ...object, ...spot })
    this.#changed()
    return true
  }

  remove(id: number) {
    const object = this.#objects.get(id)
    if (!object) return
    this.#cover(object, undefined)
    this.#objects.delete(id)
    this.#changed()
  }

  /** Replaces everything with objects that are already known to fit together, as `readSave` makes sure of. */
  load(objects: readonly SavedObject[]) {
    this.#objects.clear()
    this.#tiles.fill(undefined)
    for (const object of objects) this.#put({ ...object, id: this.#nextId++ })
    this.#changed()
  }

  #put(object: PlacedObject) {
    this.#objects.set(object.id, object)
    this.#cover(object, object.id)
  }

  #cover(object: PlacedObject, id: number | undefined) {
    for (const tile of tilesUnder(object.type, object)) this.#tiles[tile] = id
  }

  #changed() {
    for (const listener of this.#listeners) listener()
  }
}
