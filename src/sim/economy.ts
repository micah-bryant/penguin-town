import { catalogEntry, type ObjectType } from "./catalog"

export const START_COINS = 500
/** What the free build button gives: enough for everything there is, fully upgraded, and then some. */
export const FREE_BUILD_COINS = 1_000_000
/** The most coins an island can hold. Far above this, JavaScript numbers can't add a single coin exactly. */
export const MAX_COINS = 1e15

export type Level = 1 | 2 | 3

/** What each level does to income and happiness. */
const LEVEL_FACTOR = { 1: 1, 2: 2, 3: 3.5 } as const
/** Price of reaching a level, as a multiple of the building's cost. */
const UPGRADE_PRICE = { 2: 1.5, 3: 3 } as const

/** An empty island sits in the middle, at 50% happiness. */
const BASE_POINTS = 10

interface Upgradable {
  readonly type: ObjectType
  readonly level: Level
}

/** What one object contributes at its level. Upgrades don't add crowding. */
export function effects({ type, level }: Upgradable) {
  const { income, happiness, crowding } = catalogEntry(type)
  const factor = LEVEL_FACTOR[level]
  return { income: income * factor, happiness: happiness * factor, crowding }
}

/** The price of the next level, or undefined when there is none. */
export function upgradeCost({ type, level }: Upgradable): number | undefined {
  const { kind, cost } = catalogEntry(type)
  if (kind !== "building" || level === 3) return undefined
  return cost * UPGRADE_PRICE[level === 1 ? 2 : 3]
}

/** Everything spent on an object so far. */
export function refund({ type, level }: Upgradable): number {
  const { cost } = catalogEntry(type)
  return cost * (1 + (level >= 2 ? UPGRADE_PRICE[2] : 0) + (level === 3 ? UPGRADE_PRICE[3] : 0))
}

export interface Summary {
  fun: number
  crowding: number
  /** 0 to 100. */
  happiness: number
  /** What happiness does to all income: 0.5 to 1.5. */
  multiplier: number
  incomePerMinute: number
}

/**
 * Happiness is the good points' share of all points. Good is 10 + fun, bad is 10 + crowding.
 * The two tens put an empty island at 50% and soften the effect of the first buildings.
 */
export function summarize(objects: Iterable<Upgradable>): Summary {
  let income = 0
  let fun = 0
  let crowding = 0
  for (const object of objects) {
    const effect = effects(object)
    income += effect.income
    fun += effect.happiness
    crowding += effect.crowding
  }
  const good = BASE_POINTS + fun
  const happiness = (100 * good) / (good + BASE_POINTS + crowding)
  const multiplier = 0.5 + happiness / 100
  return { fun, crowding, happiness, multiplier, incomePerMinute: income * multiplier }
}
