export interface CatalogEntry {
  name: string
  /** Only buildings can be entered. Places are outdoors. */
  kind: "building" | "place" | "decoration"
  /** Footprint in tiles when not rotated; the front faces the +depth side. */
  width: number
  depth: number
  /** Holding the button and dragging lays a trail of these. */
  paintable?: true
  /** An island can only have one. */
  unique?: true
  /** Can only stand near the coast. */
  coastal?: true
  /** Stands in the sea instead of on land. */
  afloat?: true
}

type Where = Pick<CatalogEntry, "coastal" | "afloat">

/** A building there can only be one of. */
function landmark(name: string, [width, depth]: [number, number], where: Where = {}): CatalogEntry {
  return { name, kind: "building", width, depth, unique: true, ...where }
}

/** Somewhere outdoors that penguins like to go. There can only be one of each. */
function place(name: string, size: [number, number], where?: Where): CatalogEntry {
  return { ...landmark(name, size, where), kind: "place" }
}

function decoration(name: string): CatalogEntry {
  return { name, kind: "decoration", width: 1, depth: 1 }
}

/** Everything that can be placed on the island. */
const CATALOG = {
  coffeeShop: landmark("Coffee Shop", [2, 2]),
  pizzaParlor: landmark("Pizza Parlor", [3, 2]),
  surfShop: landmark("Surf Shop", [3, 2], { coastal: true }),
  giftShop: landmark("Gift Shop", [2, 2]),
  sportShop: landmark("Sport Shop", [2, 2]),
  mineShack: landmark("Mine Shack", [3, 3]),
  petShop: landmark("Pet Shop", [2, 2]),
  phoneOffice: landmark("Phone Office", [2, 2]),
  nightClub: landmark("Night Club", [3, 3]),
  hotel: landmark("Hotel", [2, 2]),
  skiLodge: landmark("Ski Lodge", [3, 3]),
  mall: landmark("Mall", [4, 3]),
  theater: landmark("Theater", [4, 3]),
  igloo: { name: "Igloo", kind: "building", width: 2, depth: 2 },
  iceRink: landmark("Ice Rink", [3, 3]),
  school: landmark("School", [4, 3]),
  dojo: landmark("Dojo", [3, 3]),
  sledMountain: landmark("Sled Mountain", [5, 5]),
  lighthouse: landmark("Lighthouse", [2, 2], { coastal: true }),
  snowForts: place("Snow Forts", [3, 4]),
  petPark: place("Pet Park", [4, 4]),
  cove: place("Cove", [4, 3], { coastal: true }),
  skatePark: place("Skate Park", [4, 4]),
  iceberg: place("Iceberg", [5, 4], { afloat: true }),
  path: { ...decoration("Path"), paintable: true },
  pineTree: decoration("Pine Tree"),
  lampPost: decoration("Lamp Post"),
  bench: decoration("Bench"),
  snowman: decoration("Snowman"),
  campfire: decoration("Campfire"),
} satisfies Record<string, CatalogEntry>

export type ObjectType = keyof typeof CATALOG

export const OBJECT_TYPES = Object.keys(CATALOG) as ObjectType[]

export function catalogEntry(type: ObjectType): CatalogEntry {
  return CATALOG[type]
}
