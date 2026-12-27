import { catalogEntry, type ThingType } from "./catalog"
import { coastRadius } from "./coast"
import { angular, round, smooth, type Spot, way } from "./shapes"

// Where everything on the island is, after the map and the outdoor scenes of the original game.

/** Something that stands on the island. */
export interface Thing {
  type: ThingType
  /** Its middle, and which way it faces: an angle in degrees, 0 for south, where the view starts from, and 90 for east. */
  x: number
  z: number
  turn: number
  /** How large it is, beside its model: as its kind says in the catalog, unless it is one of a few of different sizes. */
  size: number
  /** How high it stands, when on top of something else rather than on the ground. */
  up?: number
}

/** Something to do on the bare snow, or from the edge of it out in the sea, where nothing stands. */
export type Play = "snowAngel" | "snowball" | "swim" | "shoreFishing" | "crowd"

export interface PlaySpot {
  type: Play
  /** Where on the snow, or on the edge of it for what is done facing the sea; and which way it faces. */
  x: number
  z: number
  turn: number
}

export const at = (type: ThingType, x: number, z: number, turn = 0, size = catalogEntry(type).size): Thing => ({
  type,
  x,
  z,
  turn,
  size,
})

/**
 * What a piece of ground looks like. A bank is a low heap of snow that penguins walk round, and a terrace is
 * paved and a few steps up; the rest is flat.
 */
type Look = "trodden" | "dirt" | "pavement" | "brick" | "road" | "deck" | "bank" | "terrace"

export interface Ground {
  look: Look
  outline: readonly Spot[]
}

export const ground = (look: Look, outline: readonly Spot[]): Ground => ({ look, outline })

/** The ways of trodden snow between the areas. */
export const WAYS: readonly Ground[] = [
  // From the Beach along the Town and past the Plaza to the Cove.
  ground(
    "trodden",
    way("-25.9,3.6 -21.6,3.4 -17.6,7 -9.2,9.4 -2,7.3 3.4,4.2 8.4,9.2 17.5,10.9 23.8,10.6 26,10.9", 3.4),
  ),
  ground("trodden", round([-25.6, 3.4], 4.1, 3.1)),
  // The Ski Village's clearing, with ways to the Beach, the Town and the stadium.
  ground("trodden", smooth("-17.6,-5.5 -13.2,-10.4 -8.1,-9.6 -4.9,-7.8 -5.4,-5.2 -10.4,-4.2 -14.6,-3.6")),
  ground("trodden", way("-21.8,2.8 -20.2,-2 -16.2,-4.5", 2.8)),
  ground("trodden", way("-8.4,-5.6 -3.6,-4.2 -0.8,-0.6 2.2,2.5", 2.8)),
  ground("trodden", way("-4.8,-4.8 -3.6,-9 -1.7,-11.8", 2.7)),
  // Where the ways meet, at the Snow Forts.
  ground("trodden", smooth("8.1,-4.8 6.8,-0.6 3.5,1.1 0.3,-0.2 -1.7,-2.9 -1.5,-5.6 0.1,-9 3.5,-10.7 6.8,-9")),
  // Between the Town and the Plaza, and where the ways into the forest and past the igloos meet.
  ground("trodden", round([5.8, 2.4], 3.6, 3.8)),
  ground("trodden", round([6.2, 12.9], 2.8, 2.1)),
  // Behind the Plaza, past the Pet Park, to the School.
  ground("trodden", way("6.4,-1.4 9.2,-4 14,-4.1 18.2,-4.7 20.7,-6", 2.7)),
  // From the School winding up to the walkway to the Dojo.
  ground("trodden", way("12.2,-23.8 12.3,-21 15.1,-18.6 18.3,-16.4 19.3,-13 19.2,-9.6 18.6,-6", 2.1)),
  // Down to the Dock, and to the igloos and round them.
  ground("trodden", way("-21.3,4.2 -20.7,11.2 -17.4,16.8", 3.2)),
  ground("trodden", way("-14.8,8.4 -13.4,13.4 -16.2,16.8", 2.8)),
  ground("trodden", way("-13.2,13.4 -9.2,14.8 -3.4,16 2.2,14.8 4.2,10.4 3.1,4.2", 2.9)),
  // Through the forest, round the clump in its middle.
  ground("trodden", way("11.5,10.6 9.2,14.8 9.8,20.4 12.6,24.1 17.6,24.4 21.8,21.6 23,16.2 24.4,11.2", 2.7)),
  ground(
    "trodden",
    smooth("9.8,17 11.3,18 14,18.3 18.2,18.3 20.7,17.8 22.2,16.3 22.6,19 22.1,21.6 18.8,24.4 12.6,24.4 10.1,22.1"),
  ),
  ground("trodden", way("4.2,13.4 7.3,14.6 9.5,14.8", 2.2)),
]

/** What is paved or bare. */
export const SQUARES: readonly Ground[] = [
  // The Town's square, and the bare earth below its steps.
  ground("dirt", smooth("-12.2,6.2 -9.6,5.9 -7,6 -5.1,6 -4.8,7 -5.7,7.8 -7.2,8.3 -9.2,8.4 -11,7.8")),
  ground(
    "terrace",
    angular("-15.4,1 -15.5,3.9 -12.7,6.7 -9.6,6.2 -7,6.3 -4.2,6 -3.5,3.5 -3.8,1 -5.9,-0.5 -9.2,-1.1 -12.6,-0.5"),
  ),
  // The Plaza.
  ground("dirt", smooth("13.5,6.7 18.1,6 21.6,6.7 19.7,8.1 17.4,8.8 15.1,8.1")),
  ground(
    "pavement",
    smooth("9.4,4.8 10.2,2.4 14.3,1.1 18.1,0.5 22.6,0.8 26.4,2.5 27,5 25.1,7 21.6,6.8 17.6,6.4 14.3,7.3 11.2,7.1"),
  ),
  // The School's yard: a road past the Mine Shack to the Skate Park, and the brick round before the School's steps.
  ground(
    "road",
    smooth("20.2,-8.1 22.2,-7.2 25.2,-7.1 27.2,-6.5 28.8,-6.9 29,-8.4 27.7,-9.8 27.5,-12.7 25.8,-12.9 24.2,-11"),
  ),
  ground("brick", round([23.5, -9.9], 1.6)),
  // The stadium's wooden deck.
  ground("deck", smooth("-8.2,-23.3 0.8,-24.5 9.7,-23.2 10.1,-19 9.3,-15.4 8.7,-12.9 0.8,-12.1 -7.9,-12.8 -8.8,-17.3")),
]

/** The banks of snow between the ways, and how large the pines on each are. */
export const BANKS: readonly { outline: readonly Spot[]; apart?: number; sizes?: readonly [number, number] }[] = [
  // Where the ways cross between the Town and the Plaza, and on the way down from the Beach.
  { outline: round([1.4, 2.6], 1.7, 1.4), apart: 0.9, sizes: [0.6, 0.9] },
  { outline: smooth("-21.3,4 -20.2,3.6 -19.3,4.8 -19.7,6.2 -20.8,6"), apart: 0.95, sizes: [0.7, 1.1] },
  // Between the Beach, the Town and the Dock.
  {
    outline: smooth("-26,9.4 -24.3,7.3 -23,9.1 -22.4,11.5 -22.8,14.8 -24.2,13.9 -25.9,11.8"),
  },
  {
    outline: smooth("-18.4,9.4 -16.7,9.1 -15.8,12.3 -17.6,14.1 -18.7,12.3"),
  },
  // Behind the Town.
  {
    outline: way("-16.4,-0.4 -14.3,-1.8 -11.2,-2.6 -8.1,-2.7 -5.9,-2.4", 1.4),
  },
  // Behind the Ski Village, and west of the mountain.
  {
    outline: smooth("-15.7,-19.5 -12,-20.5 -9.7,-18.2 -10,-16.4 -13.3,-16.9"),
  },
  {
    outline: smooth("-27.7,-16.5 -26.1,-17.8 -25.9,-12.6 -26.4,-7.4 -29.1,-8.2 -30,-11.5"),
  },
  // Between the mountain and the Beach, and behind the mountain by the sea.
  { outline: smooth("-29.4,-4.4 -27.2,-5.6 -24.6,-5.2 -23.8,-4 -25.4,-3 -28,-2.8") },
  { outline: way("-21.4,-20.4 -18.6,-21.4 -15.8,-22", 1.5) },
  // Behind the Snow Forts, on their left.
  {
    outline: way("-0.4,-7.4 -0.3,-9 1.1,-10.3 4.5,-10.8", 1.2),
    apart: 0.85,
  },
  // Behind the School and the Mine Shack.
  {
    outline: smooth("17.9,-18.8 20.5,-17.7 23.4,-18.1 24.4,-17.7 23.9,-18.9 21.6,-19.9 18.4,-20.8"),
  },
  // Between the igloos and the forest, and behind the igloos.
  {
    outline: way("6.6,8.8 6.7,11", 1.8),
  },
  {
    outline: way("-11.3,19.3 -9.3,21 -4.3,22.6 1.7,22.9", 1.8),
  },
  // On the shore between the Dock and the forest.
  { outline: way("-6.8,23.2 -4.2,24.4 -0.8,25 2.2,24.9", 1.2), apart: 1.1 },
  // The forest: the clump in its middle, and the woods all round.
  {
    outline: way("12.3,14.8 13.4,13.6 15.7,13.2 18.3,13.5 19.7,14.5", 1.3),
    sizes: [1.2, 1.8],
  },
  {
    outline: smooth("13.1,21 15.2,20.4 18.3,20.5 19.3,21.4 18,22.3 14.9,22.5 13.2,21.9"),
    apart: 0.85,
    sizes: [0.9, 1.4],
  },
  {
    outline: smooth(
      "5.3,17 7.6,16.6 8.4,19.6 10.5,24.8 14.4,25.6 17.5,25.3 19.5,23.8 20,24.3 18,25.6 14.7,27.4 8.9,27.3 4.5,24.6",
    ),
    apart: 0.95,
    sizes: [1, 1.8],
  },
  {
    outline: way("25,15 25,17.1 24.3,18.9", 1.6),
    sizes: [1, 1.6],
  },
  // By the sea east of the Plaza.
  { outline: smooth("31.7,-1 33.3,-1.3 34.3,0.3 33.8,2.2 32.1,2"), apart: 0.85, sizes: [0.9, 1.4] },
  // Between the Plaza and the Cove, and behind the Cove on its other side.
  {
    outline: smooth("28.7,8.1 30.2,6.9 31.5,7.1 31.3,8.2 30,9"),
    apart: 0.85,
    sizes: [0.8, 1.2],
  },
  {
    outline: smooth("27.7,16.7 29.3,16.9 29.5,17.8 27.7,19 25.9,19 25.9,17.8"),
    sizes: [0.9, 1.5],
  },
]

/** A rock at the water's edge: so many degrees round the island from the east by the south, and `out` from the snow. */
function seaRock(type: ThingType, degrees: number, turn: number, size = 1, out = 0.35): Thing {
  const around = (degrees * Math.PI) / 180
  const far = coastRadius(around) + out
  return at(type, Math.cos(around) * far, Math.sin(around) * far, turn, size)
}

/** Rocks all round the shore, clear of where penguins swim and fish and of the boat's ride. */
const SEA_ROCKS: readonly Thing[] = [
  seaRock("flatRocks", 5, 100, 0.9, 0.5),
  seaRock("seaStack", 31, 60, 0.9),
  seaRock("beachRocks", 45, 40),
  seaRock("flatRocks", 54, 200),
  seaRock("beachRocks", 68, 10, 0.8),
  seaRock("seaStack", 80, 350, 1.15),
  seaRock("flatRocks", 91, 20, 1.1),
  seaRock("beachRocks", 106, 165, 0.75),
  seaRock("beachRocks", 148, 50, 0.8),
  seaRock("flatRocks", 169, 70),
  seaRock("beachRocks", 180, 95, 0.7),
  seaRock("beachRocks", 211, 120),
  seaRock("seaStack", 220, 210, 1.2),
  seaRock("flatRocks", 230, 150, 1.1),
  seaRock("beachRocks", 243, 190),
  seaRock("flatRocks", 268, 175, 0.8),
  seaRock("beachRocks", 319, 220),
  seaRock("seaStack", 329, 240, 0.9),
  seaRock("beachRocks", 353, 260, 0.8),
]

/** The buildings and places, and everything else but the pines of the woods. */
export const PLACED: readonly Thing[] = [
  // The Beach in the west, with the Lighthouse at the water.
  at("lighthouse", -30.5, 0.4, 50),
  at("beachChair", -28.2, 3.6, 300),
  at("beachChair", -27.7, 4.8, 285),
  at("bucket", -26.5, 5.9, 20),
  at("driftwood", -28.4, 6.8, 35),
  at("campfire", -24.8, 0.8),
  at("arrowSign", -23.6, 5.2, 10),

  // The Ski Village: the mountain, and the shops in an arc on its right, round an open middle. Its gate is on the way up
  // from the Beach.
  at("sledMountain", -19.6, -12, 12),
  at("skiLodge", -11.5, -12.1, 6),
  at("sportShop", -8.2, -11.8, -18),
  at("phoneOffice", -6.9, -8.3, -38),
  at("villageGate", -21, 0),
  at("toursBooth", -18.8, -4.5, 40),
  at("woodRail", -13, -5.1, 6),
  at("woodRail", -11.3, -5.1, -6),
  at("arrowSign", -9.4, -5.6, -20),

  // The stadium behind: the rink between its stands, with the commentators and the snacks at its back.
  at("iceRink", 0.8, -17.3),
  at("bleachers", -6.4, -19.4, 90),
  at("bleachers", -6.4, -15.5, 90),
  at("bleachers", 8, -19.4, 270),
  at("bleachers", 8, -15.5, 270),
  at("stadiumBooth", -1.9, -22.9, 4),
  at("snackStand", 2.9, -23, -4),
  at("fishDogCart", -4.7, -22.7, 5),

  // The Snow Forts, where the ways meet.
  at("snowForts", 3.5, -5.9),

  // The Town, in a shallow arc on its square, with a planter at each end.
  at("coffeeShop", -12.3, 2, 20),
  at("nightClub", -9.2, 1.2),
  at("giftShop", -6.1, 2, -20),
  at("cafeTable", -11.2, 3.7, 14),
  at("planter", -16.2, 2.5),
  at("planter", -2.8, 3.8),
  at("lampPost", -15.9, 1.4),
  at("lampPost", -3, 4.9),
  at("bench", -14.2, 3.5, 60),

  // The igloos, on both sides of a way of their own.
  at("igloo", -6.6, 18, 160),
  at("igloo", -3.4, 19, 185),
  at("igloo", -0.2, 18.3, 200),
  at("igloo", -7.4, 12.2, 20),
  at("igloo", -4.1, 12.9, 5),
  at("igloo", -0.9, 12.3, -15),
  at("snowman", 2.1, 17.2, 160),
  at("snowman", -10.2, 16.5, 25),
  at("lampPost", -5.6, 14.3),
  at("lampPost", 1.6, 13.5),

  // The Plaza, in an arc too, and the Pet Park behind on its left, with its gate where penguins go in.
  at("petPark", 13.7, -10.4),
  at("petGate", 13, -5.3),
  at("petShop", 11.3, 4.1, 26),
  at("hotel", 13.9, 2.8, 13),
  at("mall", 16.8, 2.1, 3),
  at("theater", 20.6, 2.2, -6),
  at("pizzaParlor", 24, 3.6, -26),
  at("planter", 9.6, 6),
  at("lampPost", 11.2, 7.1),
  at("lampPost", 24.7, 6.4),
  at("manhole", 14.3, 5.5, 20),
  at("pizzaTable", 21, 6, -8),
  at("bench", 18.6, 7.6, 180),
  at("arrowSign", 23.7, 7.9, 5),

  // The School and the Mine Shack on one yard, and the Skate Park by the sea.
  at("school", 22.3, -13, 22),
  at("mineShack", 26.9, -14.6, -14),
  at("skatePark", 32.6, -8.6, -16),
  // The yard's gate, with its fence along the back of the Plaza, and what lies about on the snow there.
  at("schoolGate", 20.3, -6, 270),
  at("ironFence", 21.5, -4.8, 4),
  at("ironFence", 23.2, -4.8, -4),
  at("ironFence", 24.9, -4.7, -6),
  at("oakTree", 20.6, -9.2, 20),
  at("picnicBlanket", 24, -5.9, -2),
  at("volleyball", 27.8, -2.6, -3),
  at("vegetableGarden", 25, 0.3, 8),
  at("washtub", 23.6, 0, 10),
  at("mineLantern", 28.6, -13.5, 20),
  at("stairRail", 25.6, -9, 90),
  at("arrowSign", 25.2, -12, -10),
  // The Dojo on its rock in the sea: DOJO and COURT in blender/models/dojoIsle.py say where on it. A walkway leads there.
  at("dojoIsle", 13.4, -32.6, -8),
  { ...at("dojo", 14.1, -37.58, -8), up: 1.03 * catalogEntry("dojoIsle").size },
  at("iceberg", 40.6, -23.1, -15),

  // The Cove in its bay on the east coast, down some steps from the forest, with the Surf Shop at the back of its deck.
  at("surfShop", 36.2, 6.5, -22),
  at("cove", 34, 12.1, 68),
  at("logSteps", 27.2, 11.9, 68),
  at("boulder", 21.4, 15.1, 30, 0.6),

  // The forest, with its cave in the middle of the way round.
  at("forestCave", 15.8, 16.5),
  at("stump", 12.6, 18.1),
  at("boulder", 16.5, 20.8, 20, 1.5),
  at("fallenLog", 17, 19.2, -12),
  at("boulder", 12.6, 16.6, 60, 0.7),
  at("bush", 13.1, 15.3, 20),
  at("boulder", 21, 23.6, 40, 0.9),
  ...[
    [11.9, 14.4],
    [13.7, 13.8],
    [15.3, 13.9],
    [16.9, 13.8],
    [18.4, 14.1],
    [20, 14.3],
    [6.2, 16.7],
    [8.8, 26],
    [13.2, 26.7],
    [17.6, 26.5],
    [18.8, 23.4],
    [5, 22.7],
    [25.1, 18.5],
    [25.2, 14],
  ].map(([x, z], i) => at("tallPine", x!, z!, i * 77, 1.1 + (i % 3) * 0.15)),

  // The Dock on the south-west shore.
  at("dock", -16.8, 21.8),
  at("arrowSign", -19.2, 15.3, 0),

  // The Pirate Ship, in the sea between the Beach and the Dock.
  at("ship", -30.1, 11.6, 21),

  // Heaps of snow to slide down, on the banks by the ways to the Dock and into the forest, and west of the mountain.
  at("snowSlide", -23.9, 11.2, 90),
  at("snowSlide", 6.6, 18.8, 90),
  at("snowSlide", -28.6, -11.2, 270),

  // What stands in the open between the places: a tall pine at the crossing, with a bench and lamps by it, and a few
  // things by the ways.
  at("tallPine", 1.4, 2.4, 40, 1.1),
  at("bench", 1.4, 4.9),
  at("lampPost", -0.4, 1),
  at("lampPost", 3.6, 2.4),
  at("arrowSign", 3.9, 4.6, 15),
  at("campfire", 0.6, 9.3),
  at("lampPost", -12.6, 9.4),
  at("bench", -13.9, 10.4, 40),
  at("snowman", 16.8, -2.4, -15),
  at("lampPost", 9.3, -2),
  at("bush", 18.3, -1.9, 70),
  at("boulder", 30.6, 3.9, 80, 0.8),
  at("lampPost", 25.9, 10),
  at("bush", -21.9, 2.4, 30),

  // Bushes and rocks along the edges.
  at("bush", -17.2, 1.5, 0, 1.1),
  at("bush", -3, 2.3, 40),
  at("rockPile", -22.7, 8.7, 80),
  at("bush", 12.2, 1.4, 90),
  at("bush", 21.7, 13.6, 10),
  at("bush", -10.3, -1.5, 60, 0.9),
  at("boulder", -22.8, -5.6, 20),
  at("rockPile", 6.2, 10.4, 10, 0.8),
  at("bush", -18.2, 13.4, 30),

  ...SEA_ROCKS,
]

/**
 * What stands on the island only at Christmas, where it stood at the original's Christmas Party of 2008. Only
 * pines make way for it: see src/sim/town.ts.
 */
export const AT_CHRISTMAS: readonly Thing[] = [
  // In the Ski Village, between the chairlift and the Ski Lodge.
  at("giantSnowman", -12.5, -8.4),
  // In the forest, right of the cave.
  at("logCabin", 20.2, 17),
]

/**
 * Where the guided tour goes: by which tiles, and what it stops to look at from there. It begins and ends by its booth, and
 * goes back the way it came only where there is no other.
 */
export const TOUR_STOPS: readonly { at: readonly [x: number, z: number]; look?: ThingType }[] = [
  { at: [-17, -4] },
  { at: [-18, -6], look: "sledMountain" },
  { at: [-3, -5] },
  { at: [-3, -10] },
  { at: [-5, -11], look: "iceRink" },
  { at: [-4, -9] },
  { at: [-2, -2], look: "snowForts" },
  { at: [12, -3], look: "petPark" },
  { at: [16, -5], look: "school" },
  { at: [15, -3] },
  { at: [16, 9], look: "mall" },
  { at: [25, 10], look: "cove" },
  { at: [10, 15], look: "forestCave" },
  { at: [-4, 15], look: "igloo" },
  { at: [-17, 16], look: "dock" },
  { at: [-12, 6], look: "nightClub" },
  { at: [-25, 3], look: "lighthouse" },
  { at: [-20, -3] },
]

const play = (type: Play, x: number, z: number, turn = 0): PlaySpot => ({ type, x, z, turn })

/** A spot on the edge of the snow, so many degrees round the island from the east by the south, facing the sea. */
function shore(type: Play, degrees: number): PlaySpot {
  const around = (degrees * Math.PI) / 180
  const out = coastRadius(around)
  // Along the edge of the snow, from a little before to a little after, and so straight out to sea.
  const [before, after] = [around - 0.03, around + 0.03].map((angle) => [angle, coastRadius(angle)] as const)
  const [dx, dz] = [
    Math.cos(after![0]) * after![1] - Math.cos(before![0]) * before![1],
    Math.sin(after![0]) * after![1] - Math.sin(before![0]) * before![1],
  ]
  return play(type, Math.cos(around) * out, Math.sin(around) * out, (Math.atan2(dz, -dx) * 180) / Math.PI)
}

/** What there is to do on the bare snow and in the sea. */
export const PLAY_SPOTS: readonly PlaySpot[] = [
  play("snowAngel", -22.7, 16.7, 10),
  play("snowAngel", -3.8, 7.6, -10),
  play("snowAngel", -23.6, -0.8, 0),
  play("snowball", 15.4, -21.8),
  play("snowball", -31.5, -15.1),
  play("crowd", -8.4, 4.5),
  shore("swim", 176),
  shore("swim", 143),
  shore("swim", 193),
  shore("shoreFishing", 184),
  shore("shoreFishing", 163),
  shore("shoreFishing", 201),
]
