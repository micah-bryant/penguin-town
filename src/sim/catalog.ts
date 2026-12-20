export interface CatalogEntry {
  name: string
  /** Only buildings can be upgraded. */
  kind: "building" | "decoration"
  /** Footprint in tiles when not rotated; the front faces the +depth side. */
  width: number
  depth: number
  cost: number
  /** Coins per minute before happiness is counted. */
  income: number
  happiness: number
  /** How much it wears on happiness. */
  crowding: number
  /** Holding the button and dragging lays a trail of these. */
  paintable?: true
}

function building(
  name: string,
  [width, depth]: [number, number],
  cost: number,
  effects: { income?: number; happiness?: number; crowding?: number },
): CatalogEntry {
  return { name, kind: "building", width, depth, cost, income: 0, happiness: 0, crowding: 0, ...effects }
}

function decoration(name: string, cost: number, happiness: number): CatalogEntry {
  return { name, kind: "decoration", width: 1, depth: 1, cost, income: 0, happiness, crowding: 0 }
}

/** Everything that can be placed on the island. */
const CATALOG = {
  coffeeShop: building("Coffee Shop", [2, 2], 150, { income: 30, happiness: 2, crowding: 4 }),
  pizzaParlor: building("Pizza Parlor", [3, 2], 400, { income: 70, happiness: 2, crowding: 8 }),
  giftShop: building("Gift Shop", [2, 2], 900, { income: 140, crowding: 12 }),
  petShop: building("Pet Shop", [2, 2], 1200, { income: 100, happiness: 8, crowding: 8 }),
  nightClub: building("Night Club", [3, 3], 2000, { income: 260, happiness: 10, crowding: 20 }),
  skiLodge: building("Ski Lodge", [3, 3], 3500, { income: 400, happiness: 12, crowding: 22 }),
  theater: building("Theater", [4, 3], 6000, { income: 650, happiness: 20, crowding: 30 }),
  igloo: building("Igloo", [2, 2], 100, { happiness: 4 }),
  iceRink: building("Ice Rink", [3, 3], 600, { happiness: 20 }),
  dojo: building("Dojo", [3, 3], 1500, { happiness: 40 }),
  lighthouse: building("Lighthouse", [2, 2], 3000, { happiness: 70 }),
  path: { ...decoration("Path", 2, 0), paintable: true },
  pineTree: decoration("Pine Tree", 20, 1),
  lampPost: decoration("Lamp Post", 25, 1),
  bench: decoration("Bench", 25, 1),
  snowman: decoration("Snowman", 30, 1),
  campfire: decoration("Campfire", 40, 1),
} satisfies Record<string, CatalogEntry>

export type ObjectType = keyof typeof CATALOG

export const OBJECT_TYPES = Object.keys(CATALOG) as ObjectType[]

export function catalogEntry(type: ObjectType): CatalogEntry {
  return CATALOG[type]
}
