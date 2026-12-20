export interface CatalogEntry {
  name: string
  /** Only buildings can be entered and upgraded. Places are outdoors. */
  kind: "building" | "place" | "decoration"
  /** Footprint in tiles when not rotated; the front faces the +depth side. */
  width: number
  depth: number
  cost: number
  /** Coins per minute before happiness is counted. */
  income: number
  /** Points that raise happiness. The player sees them as "Fun". */
  happiness: number
  /** Points that lower happiness. */
  crowding: number
  /** Holding the button and dragging lays a trail of these. */
  paintable?: true
  /** An island can only have one. */
  unique?: true
  /** Can only stand near the coast. */
  coastal?: true
  /** Stands in the sea instead of on land. */
  afloat?: true
}

type Effects = Partial<Pick<CatalogEntry, "income" | "happiness" | "crowding" | "coastal">>

function building(name: string, [width, depth]: [number, number], cost: number, effects: Effects): CatalogEntry {
  return { name, kind: "building", width, depth, cost, income: 0, happiness: 0, crowding: 0, ...effects }
}

/** A building there can only be one of. */
function landmark(...details: Parameters<typeof building>): CatalogEntry {
  return { ...building(...details), unique: true }
}

/** Somewhere outdoors that penguins like to go. There can only be one of each. */
function place(
  name: string,
  [width, depth]: [number, number],
  cost: number,
  happiness: number,
  where: Pick<CatalogEntry, "coastal" | "afloat"> = {},
): CatalogEntry {
  return { name, kind: "place", width, depth, cost, income: 0, happiness, crowding: 0, unique: true, ...where }
}

function decoration(name: string, cost: number, happiness: number): CatalogEntry {
  return { name, kind: "decoration", width: 1, depth: 1, cost, income: 0, happiness, crowding: 0 }
}

/** Everything that can be placed on the island. */
const CATALOG = {
  coffeeShop: landmark("Coffee Shop", [2, 2], 150, { income: 40, happiness: 2, crowding: 4 }),
  pizzaParlor: landmark("Pizza Parlor", [3, 2], 300, { income: 60, happiness: 2, crowding: 8 }),
  surfShop: landmark("Surf Shop", [3, 2], 700, { income: 90, happiness: 6, crowding: 8, coastal: true }),
  giftShop: landmark("Gift Shop", [2, 2], 1200, { income: 130, crowding: 12 }),
  sportShop: landmark("Sport Shop", [2, 2], 1700, { income: 160, happiness: 2, crowding: 10 }),
  mineShack: landmark("Mine Shack", [3, 3], 2400, { income: 200, crowding: 14 }),
  petShop: landmark("Pet Shop", [2, 2], 3000, { income: 190, happiness: 8, crowding: 8 }),
  phoneOffice: landmark("Phone Office", [2, 2], 4000, { income: 260, crowding: 16 }),
  nightClub: landmark("Night Club", [3, 3], 5500, { income: 320, happiness: 10, crowding: 20 }),
  hotel: landmark("Hotel", [2, 2], 7500, { income: 400, happiness: 6, crowding: 20 }),
  skiLodge: landmark("Ski Lodge", [3, 3], 10_000, { income: 480, happiness: 12, crowding: 22 }),
  mall: landmark("Mall", [4, 3], 15_000, { income: 650, happiness: 4, crowding: 36 }),
  theater: landmark("Theater", [4, 3], 20_000, { income: 760, happiness: 20, crowding: 30 }),
  igloo: building("Igloo", [2, 2], 100, { happiness: 4 }),
  iceRink: landmark("Ice Rink", [3, 3], 500, { happiness: 20 }),
  school: landmark("School", [4, 3], 2500, { happiness: 30 }),
  dojo: landmark("Dojo", [3, 3], 4000, { happiness: 45 }),
  sledMountain: landmark("Sled Mountain", [5, 5], 8000, { happiness: 70 }),
  lighthouse: landmark("Lighthouse", [2, 2], 12_000, { happiness: 90, coastal: true }),
  snowForts: place("Snow Forts", [3, 4], 400, 16),
  petPark: place("Pet Park", [4, 4], 1500, 26),
  cove: place("Cove", [4, 3], 2200, 30, { coastal: true }),
  skatePark: place("Skate Park", [4, 4], 3500, 40),
  iceberg: place("Iceberg", [5, 4], 6000, 55, { afloat: true }),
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
