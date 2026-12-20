export interface CatalogEntry {
  name: string
  /** Footprint in tiles when not rotated; the front faces the +depth side. */
  width: number
  depth: number
  /** Holding the button and dragging lays a trail of these. */
  paintable?: true
}

/** Everything that can be placed on the island. */
export const CATALOG = {
  coffeeShop: { name: "Coffee Shop", width: 2, depth: 2 },
  pizzaParlor: { name: "Pizza Parlor", width: 3, depth: 2 },
  giftShop: { name: "Gift Shop", width: 2, depth: 2 },
  petShop: { name: "Pet Shop", width: 2, depth: 2 },
  nightClub: { name: "Night Club", width: 3, depth: 3 },
  skiLodge: { name: "Ski Lodge", width: 3, depth: 3 },
  theater: { name: "Theater", width: 4, depth: 3 },
  igloo: { name: "Igloo", width: 2, depth: 2 },
  iceRink: { name: "Ice Rink", width: 3, depth: 3 },
  dojo: { name: "Dojo", width: 3, depth: 3 },
  lighthouse: { name: "Lighthouse", width: 2, depth: 2 },
  path: { name: "Path", width: 1, depth: 1, paintable: true },
  pineTree: { name: "Pine Tree", width: 1, depth: 1 },
  lampPost: { name: "Lamp Post", width: 1, depth: 1 },
  bench: { name: "Bench", width: 1, depth: 1 },
  snowman: { name: "Snowman", width: 1, depth: 1 },
  campfire: { name: "Campfire", width: 1, depth: 1 },
} as const satisfies Record<string, CatalogEntry>

export type ObjectType = keyof typeof CATALOG

export const OBJECT_TYPES = Object.keys(CATALOG) as ObjectType[]

export function catalogEntry(type: ObjectType): CatalogEntry {
  return CATALOG[type]
}
