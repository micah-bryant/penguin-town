interface CatalogEntry {
  name: string
  /**
   * Buildings can be entered. Places are outdoors, and penguins go there. Props are everything else that stands about;
   * the manhole is the only one that leads into a room: WAYS_DOWN in rooms.ts.
   */
  kind: "building" | "place" | "prop"
  /** How much ground it takes when not turned, in tiles, with its Christmas decorations; the front faces the +depth side. */
  width: number
  depth: number
  /**
   * How large it stands on the island, beside its model, its ground and what penguins do there, which are all in the
   * model's own units. This is what makes everything as large beside a penguin as it was in the original.
   */
  size: number
  /** How wide the way is that leads through its middle, from front to back, if there is one. */
  gap?: number
  /** It lies flat on the ground, so penguins walk over it. */
  flat?: true
  /** It stands on the ground under the snow of a bank, not on top of that. */
  inBank?: true
}

const entry =
  (kind: CatalogEntry["kind"]) =>
  (name: string, width: number, depth: number, size = 1): CatalogEntry => ({ name, kind, width, depth, size })
const [building, place, prop] = [entry("building"), entry("place"), entry("prop")]

const gate = (name: string, width: number, depth: number, gap: number, size = 1): CatalogEntry => ({
  ...prop(name, width, depth, size),
  gap,
})

/** Everything that stands on the island. Each has a model of the same name. */
const CATALOG = {
  coffeeShop: building("Coffee Shop", 1.95, 1.9, 1.28),
  pizzaParlor: building("Pizza Parlor", 1.9, 1.95, 1.28),
  surfShop: building("Surf Shop", 2.95, 1.95, 1.4),
  giftShop: building("Gift Shop", 2, 1.9, 1.28),
  sportShop: building("Sport Shop", 2, 2),
  mineShack: building("Mine Shack", 2.5, 2.75),
  petShop: building("Pet Shop", 2, 1.95, 1.26),
  phoneOffice: building("Phone Office", 1.75, 2, 1.35),
  nightClub: building("Night Club", 2.8, 2.95),
  hotel: building("Hotel", 2, 2),
  skiLodge: building("Ski Lodge", 2.6, 3),
  mall: building("Mall", 3.3, 2.85),
  theater: building("Theater", 3.55, 3),
  igloo: building("Igloo", 1.75, 2),
  school: building("School", 4, 2.8, 1.25),
  dojo: building("Dojo", 3, 3, 1.5),
  lighthouse: building("Lighthouse", 1.9, 1.9, 1.75),
  ship: building("Pirate Ship", 4.5, 2.52, 1.45),
  sledMountain: place("Sled Mountain", 7, 7, 1.35),
  iceRink: place("Ice Rink", 6, 5, 1.5),
  snowForts: place("Snow Forts", 5.6, 6, 1.45),
  petPark: place("Pet Park", 6, 6, 1.45),
  cove: place("Cove", 6, 6, 1.5),
  dock: place("Dock", 6, 6, 1.5),
  skatePark: place("Skate Park", 6, 6, 1.45),
  iceberg: place("Iceberg", 8, 6, 1.45),
  dojoIsle: place("Dojo Courtyard", 8.5, 12.1, 1.5),
  pineTree: prop("Pine Tree", 0.95, 0.95),
  lampPost: prop("Lamp Post", 0.45, 0.45),
  bench: prop("Bench", 0.9, 0.7, 1.2),
  snowman: prop("Snowman", 0.9, 0.6),
  campfire: prop("Campfire", 0.85, 1),
  // Everywhere.
  arrowSign: prop("Sign", 0.45, 0.3),
  bush: prop("Bush", 0.7, 0.65),
  boulder: prop("Boulder", 1.05, 0.85),
  rockPile: prop("Rocks", 1, 0.75),
  // In the Town, the Plaza, the Ski Village and the stadium.
  planter: prop("Planter", 1.1, 1.2),
  cafeTable: prop("Cafe Table", 1.4, 0.62),
  pizzaTable: prop("Pizza Table", 1.4, 0.62),
  petGate: gate("Pet Park Gate", 1.74, 0.5, 0.8, 1.25),
  manhole: { ...prop("Manhole", 0.85, 0.85), flat: true },
  toursBooth: prop("Tours", 1.1, 0.95, 1.15),
  villageGate: gate("Village Gate", 1.85, 0.45, 1, 1.1),
  woodRail: prop("Rail", 1.5, 0.25),
  stadiumBooth: prop("Stadium Booth", 2.35, 1.35, 1.3),
  snackStand: prop("Snack Stand", 1.9, 1.2, 1.3),
  bleachers: prop("Stands", 2.45, 1.15, 1.5),
  fishDogCart: prop("Fish Bun Cart", 0.95, 0.85),
  // In the forest and on the Beach.
  snowSlide: { ...prop("Snow Slide", 1.5, 3), inBank: true },
  tallPine: prop("Tall Pine", 0.5, 0.5), // its trunk: penguins walk under its boughs
  stump: prop("Stump", 0.85, 0.85),
  fallenLog: prop("Fallen Log", 1.8, 0.6),
  forestCave: prop("Cave", 4.5, 2.65),
  logSteps: gate("Log Steps", 1.4, 2.5, 1.1, 1.4),
  beachChair: prop("Deck Chair", 0.55, 0.8),
  bucket: prop("Bucket and Spade", 0.6, 0.45),
  beachRocks: prop("Sea Rocks", 1.6, 1),
  driftwood: prop("Driftwood", 1.45, 0.9),
  seaStack: prop("Sea Stack", 1.1, 1.05),
  flatRocks: prop("Flat Rocks", 1.6, 1.05),
  // Round the School and the Mine Shack.
  schoolGate: gate("School Gate", 1.7, 0.5, 0.78, 1.25),
  ironFence: prop("Iron Fence", 1.5, 0.2, 1.12),
  oakTree: prop("Oak Tree", 0.9, 0.9), // its trunk: penguins walk under its crown
  volleyball: prop("Volleyball Net", 2, 0.9, 1.3),
  picnicBlanket: prop("Picnic Blanket", 1.55, 0.95),
  vegetableGarden: prop("Vegetable Garden", 1.55, 1),
  washtub: prop("Washtub", 0.7, 0.7),
  mineLantern: prop("Lantern", 0.95, 0.4),
  stairRail: prop("Handrail", 0.15, 0.85),
  // Only at Christmas: AT_CHRISTMAS in layout.ts.
  giantSnowman: prop("Giant Snowman", 1.5, 1.5), // its foot: penguins walk under its arms
  logCabin: prop("Log Cabin", 3.5, 2.4),
} satisfies Record<string, CatalogEntry>

export type ThingType = keyof typeof CATALOG

export const isThing = (type: string): type is ThingType => type in CATALOG

export const THING_TYPES = Object.keys(CATALOG) as ThingType[]

export function catalogEntry(type: ThingType): CatalogEntry {
  return CATALOG[type]
}
