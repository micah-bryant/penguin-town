import { catalogEntry, type ObjectType } from "./catalog"
import {
  FREE_BUILD_COINS,
  type Level,
  MAX_COINS,
  refund,
  START_COINS,
  type Summary,
  summarize,
  upgradeCost,
} from "./economy"
import { GRID_SIZE, type Spot, suits, tileIndex, tilesUnder } from "./grid"
import type { SavedIsland, SavedObject } from "./save"

export interface PlacedObject extends SavedObject {
  readonly id: number
}

/** The whole game state: what is built, and the coins. The only place where either can change. */
export class Island {
  readonly #objects = new Map<number, PlacedObject>()
  /** Which object covers each tile. */
  readonly #tiles = Array.from<number | undefined>({ length: GRID_SIZE * GRID_SIZE })
  readonly #listeners: (() => void)[] = []
  #nextId = 1
  #coins = START_COINS
  #summary = summarize([])

  get objects(): Iterable<PlacedObject> {
    return this.#objects.values()
  }

  get coins(): number {
    return this.#coins
  }

  /** Income and happiness of the island as it stands. */
  get summary(): Summary {
    return this.#summary
  }

  /** Called when something is built, moved, upgraded or sold, but not as coins trickle in. */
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

  canAfford(cost: number): boolean {
    return this.#coins >= cost
  }

  /** True when there can only be one, and it already stands. */
  isTaken(type: ObjectType): boolean {
    if (!catalogEntry(type).unique) return false
    for (const object of this.#objects.values()) if (object.type === type) return true
    return false
  }

  /** Whether another of these could be bought, wherever it would go. */
  canBuy(type: ObjectType): boolean {
    return this.canAfford(catalogEntry(type).cost) && !this.isTaken(type)
  }

  /** Adds the income earned in this many seconds. */
  advance(seconds: number) {
    this.#gain((this.#summary.incomePerMinute / 60) * seconds)
  }

  place(type: ObjectType, spot: Spot): boolean {
    if (!this.canBuy(type) || !this.canPlace(type, spot)) return false
    this.#coins -= catalogEntry(type).cost
    this.#put({ id: this.#nextId++, type, level: 1, ...spot })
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

  upgrade(id: number): boolean {
    const object = this.#objects.get(id)
    const cost = object && upgradeCost(object)
    if (cost === undefined || !this.canAfford(cost)) return false
    this.#coins -= cost
    this.#objects.set(id, { ...object!, level: (object!.level + 1) as Level })
    this.#changed()
    return true
  }

  /** Removes an object and gives back everything spent on it. */
  sell(id: number) {
    const object = this.#objects.get(id)
    if (!object) return
    this.#cover(object, undefined)
    this.#objects.delete(id)
    this.#gain(refund(object))
    this.#changed()
  }

  /** Coins for players who only want to build and watch. */
  giveFreeBuildCoins() {
    this.#gain(FREE_BUILD_COINS)
    this.#changed()
  }

  /** Replaces everything with a save that has already been checked. */
  load({ coins, objects }: SavedIsland) {
    this.#objects.clear()
    this.#tiles.fill(undefined)
    this.#coins = coins
    for (const object of objects) this.#put({ ...object, id: this.#nextId++ })
    this.#changed()
  }

  /** Back to an empty island with the starting coins. */
  reset() {
    this.load({ coins: START_COINS, objects: [] })
  }

  #gain(coins: number) {
    this.#coins = Math.min(this.#coins + coins, MAX_COINS)
  }

  #put(object: PlacedObject) {
    this.#objects.set(object.id, object)
    this.#cover(object, object.id)
  }

  #cover(object: PlacedObject, id: number | undefined) {
    for (const tile of tilesUnder(object.type, object)) this.#tiles[tile] = id
  }

  #changed() {
    this.#summary = summarize(this.#objects.values())
    for (const listener of this.#listeners) listener()
  }
}
