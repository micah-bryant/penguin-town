import type { ObjectType } from "./catalog"
import { fitsOnIsland, footprint, GRID_SIZE, type Spot, tileIndex, tilesUnder } from "./grid"

export interface PlacedObject extends Readonly<Spot> {
  readonly id: number
  readonly type: ObjectType
}

/** Everything the player has built. The only place where it can change. */
export class Island {
  readonly #objects = new Map<number, PlacedObject>()
  /** Which object covers each tile. */
  readonly #tiles = Array.from<number | undefined>({ length: GRID_SIZE * GRID_SIZE })
  readonly #listeners: (() => void)[] = []
  #nextId = 1

  get objects(): Iterable<PlacedObject> {
    return this.#objects.values()
  }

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

  /** `movingId` is an object whose own tiles don't count as taken. */
  canPlace(type: ObjectType, spot: Spot, movingId?: number): boolean {
    const size = footprint(type, spot.rotation)
    if (!fitsOnIsland(spot, size)) return false
    for (const tile of tilesUnder(spot, size)) {
      const occupant = this.#tiles[tile]
      if (occupant !== undefined && occupant !== movingId) return false
    }
    return true
  }

  place(type: ObjectType, spot: Spot): boolean {
    if (!this.canPlace(type, spot)) return false
    this.#put({ id: this.#nextId++, type, ...spot })
    this.#changed()
    return true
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

  #put(object: PlacedObject) {
    this.#objects.set(object.id, object)
    this.#cover(object, object.id)
  }

  #cover(object: PlacedObject, id: number | undefined) {
    for (const tile of tilesUnder(object, footprint(object.type, object.rotation))) this.#tiles[tile] = id
  }

  #changed() {
    for (const listener of this.#listeners) listener()
  }
}
