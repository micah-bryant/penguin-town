import type { ThingType } from "./catalog"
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
  /** How large it is, beside its model. */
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

export const at = (type: ThingType, x: number, z: number, turn = 0, size = 1): Thing => ({ type, x, z, turn, size })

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
  ground("trodden", way("-18.5,2.6 -15.4,2.4 -12.6,5 -6.6,6.7 -1.4,5.2 2.4,3 6,6.6 12.5,7.8 17,7.6 18.6,7.8", 2.4)),
  ground("trodden", round([-18.3, 2.4], 2.9, 2.2)),
  // The Ski Village's clearing, with ways to the Beach, the Town and the stadium.
  ground("trodden", smooth("-12.6,-3.9 -9.4,-7.4 -5.8,-6.8 -5,-4.4 -7.4,-3 -10.4,-2.6")),
  ground("trodden", way("-15.6,2 -14.4,-1.4 -11.6,-3.2", 2)),
  ground("trodden", way("-6,-4 -2.6,-3 -0.6,-0.4 1.6,1.8", 2)),
  ground("trodden", way("-3.4,-3.4 -2.6,-6.4 -1.2,-8.4", 1.9)),
  // Where the ways meet, at the Snow Forts.
  ground("trodden", round([2.5, -3.4], 3.3, 4.2)),
  // Between the Town and the Plaza, and where the ways into the forest and past the igloos meet.
  ground("trodden", round([4.2, 1.8], 2.4, 2.6)),
  ground("trodden", round([4.4, 9.2], 2, 1.5)),
  // Behind the Plaza, past the Pet Park, to the School.
  ground("trodden", way("4.6,-1 6.6,-3 10,-3.1 13,-3.4 14.8,-4.4", 1.9)),
  // From the School winding up to the walkway to the Dojo.
  ground("trodden", way("8.7,-17 8.8,-15 10.8,-13.2 12.6,-11.4 13.1,-8.6", 1.5)),
  // Down to the Dock, and to the igloos and round them.
  ground("trodden", way("-15.2,3 -14.8,8 -12.4,12", 2.3)),
  ground("trodden", way("-10.6,6 -9.6,9.6 -11.6,12", 2)),
  ground("trodden", way("-9.4,9.6 -6.6,10.6 -2.4,11.4 1.6,10.6 3,7.4 2.2,3", 2.1)),
  // Through the forest, round the clump in its middle.
  ground("trodden", way("8.2,7.6 6.6,10.6 7,14.6 9,17.2 12.6,17.4 15.6,15.4 16.4,11.6 17.4,8", 1.9)),
  ground("trodden", smooth("7.4,13.8 9.4,13 13,13.1 15.4,12.8 15.8,15.4 13.4,17.4 9,17.4 7.2,15.8")),
  ground("trodden", way("3,9.6 5.2,10.4 6.8,10.6", 1.6)),
]

/** What is paved or bare. */
export const SQUARES: readonly Ground[] = [
  // The Town's square, and the bare earth below its steps.
  ground("dirt", smooth("-9.4,5.4 -6.9,5.1 -4.4,5.2 -2.6,5.2 -2.3,6.1 -3.2,6.9 -4.6,7.4 -6.6,7.5 -8.3,6.9")),
  ground(
    "terrace",
    angular("-12.5,0.4 -12.6,3.2 -9.9,5.9 -6.9,5.4 -4.4,5.5 -1.8,5.2 -1.1,2.8 -1.4,0.4 -3.4,-1.1 -6.6,-1.6 -9.8,-1.1"),
  ),
  // The Plaza.
  ground("dirt", smooth("8.6,5.5 13,4.9 16.4,5.5 14.6,7.1 12.4,8 10.2,7.1")),
  ground(
    "pavement",
    smooth("4.7,3.7 5.4,1.4 9.4,0.2 13,-0.4 17.4,-0.1 21,1.5 21.6,3.9 19.8,5.8 16.4,5.6 12.6,5.3 9.4,6.1 6.4,5.9"),
  ),
  // The School's yard: a road past the Mine Shack to the Skate Park, and the brick round before the School's steps.
  ground(
    "road",
    smooth("13.8,-5.6 15.6,-4.8 18.4,-4.8 20.2,-3.2 21.6,-2.8 20.7,-4.8 19.9,-6.6 20.3,-9.7 18.8,-9.9 17.4,-8.2"),
  ),
  ground("brick", round([16.7, -6.6], 1.35)),
  // The stadium's wooden deck.
  ground("deck", smooth("-5.4,-16.4 0.6,-17.2 6.6,-16.4 7,-12.4 6.4,-9.4 0.6,-8.9 -5.2,-9.4 -5.8,-12.4")),
]

/** The banks of snow between the ways, and how large the pines on each are. */
export const BANKS: readonly { outline: readonly Spot[]; apart?: number; sizes?: readonly [number, number] }[] = [
  // Between the Beach, the Town and the Dock.
  {
    outline: smooth("-18.7,6.6 -17.4,5 -16.4,6.4 -15.9,8.2 -16.2,10.8 -17.3,10.1 -18.6,8.5"),
  },
  {
    outline: smooth("-13.2,6.6 -11.9,6.4 -11.2,8.8 -12.6,10.2 -13.4,8.8"),
  },
  // Behind the Town.
  {
    outline: way("-12,-0.2 -10.4,-1.3 -8,-1.9 -5.6,-2 -3.9,-1.7", 1.05),
  },
  // Behind the Ski Village, and west of the mountain.
  {
    outline: smooth("-11.4,-14 -8.6,-14.8 -6.8,-13 -7,-11.6 -9.6,-12"),
  },
  {
    outline: smooth("-19.8,-12 -18.6,-13 -18.4,-9 -18.8,-5 -20.9,-5.6 -21.6,-8.2"),
  },
  // Behind the Snow Forts, on their left.
  {
    outline: way("-0.4,-5.2 -0.3,-6.4 0.8,-7.4 3.4,-7.8", 0.9),
    apart: 0.85,
  },
  // Behind the School and the Mine Shack.
  {
    outline: smooth("12.6,-13.4 14.6,-12.6 16.8,-12.9 17.6,-12.6 17.2,-13.5 15.4,-14.3 13,-15"),
  },
  // Between the igloos and the forest, and behind the igloos.
  {
    outline: way("4.7,6.2 4.8,7.9", 1.4),
  },
  {
    outline: way("-8.4,13.7 -6.8,15 -3,16.2 1.6,16.4", 1.4),
  },
  // The forest: the clump in its middle, and the woods all round.
  {
    outline: way("8.6,10.6 9.4,9.7 11.2,9.4 13.2,9.6 14.3,10.4", 1),
    sizes: [1.2, 1.8],
  },
  {
    outline: smooth("9.2,15 10.8,14.5 13.2,14.6 14,15.3 13,16 10.6,16.1 9.3,15.7"),
    apart: 0.85,
    sizes: [0.9, 1.4],
  },
  {
    outline: smooth(
      "3.4,11.8 5.2,11.5 5.8,13.8 7.4,17.8 10.4,18.4 12.8,18.2 14.3,17 14.7,17.4 13.2,18.4 10.6,19.8 6.2,19.7 2.8,17.6",
    ),
    apart: 0.95,
    sizes: [1, 1.8],
  },
  {
    outline: way("17.9,10.6 17.9,12.2 17.3,13.6", 1.2),
    sizes: [1, 1.6],
  },
  // By the sea east of the Plaza.
  { outline: smooth("22.6,-0.8 23.8,-1 24.6,0.2 24.2,1.7 22.9,1.5"), apart: 0.85, sizes: [0.9, 1.4] },
  // Between the Plaza and the Cove, and behind the Cove on its other side.
  {
    outline: smooth("20.4,5.8 21.6,4.9 22.6,5 22.4,5.9 21.4,6.5"),
    apart: 0.85,
    sizes: [0.8, 1.2],
  },
  {
    outline: smooth("19.8,11.9 21,12 21.2,12.7 19.8,13.6 18.4,13.6 18.4,12.7"),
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
  seaRock("beachRocks", 152, 50, 0.8),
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
  at("lighthouse", -22.35, -0.1, 50),
  at("beachChair", -20.4, 2.6, 300),
  at("beachChair", -20, 3.6, 285),
  at("bucket", -19, 4.5, 20),
  at("driftwood", -20.6, 5.2, 35),
  at("campfire", -17.6, 0.2),
  at("arrowSign", -16.6, 3.9, 10),

  // The Ski Village: the mountain, and the shops in an arc on its right, round an open middle. Its gate is on the way up
  // from the Beach.
  at("sledMountain", -14, -8.6, 12),
  at("skiLodge", -8.3, -9.4, 6),
  at("sportShop", -5.4, -8.7, -18),
  at("phoneOffice", -4.1, -5.9, -38),
  at("villageGate", -15, 0),
  at("toursBooth", -13.4, -3.2, 40),
  at("woodRail", -9.6, -3, 6),
  at("woodRail", -8.1, -3, -6),
  at("arrowSign", -6.4, -3.5, -20),

  // The stadium behind: the rink between its stands, with the commentators and the snacks at its back.
  at("iceRink", 0.6, -12.4),
  at("bleachers", -4.2, -13.8, 90),
  at("bleachers", -4.2, -11.2, 90),
  at("bleachers", 5.4, -13.8, 270),
  at("bleachers", 5.4, -11.2, 270),
  at("stadiumBooth", -1.2, -16.1, 4),
  at("snackStand", 2, -16.2, -4),
  at("fishDogCart", -3.2, -16.2, 5),

  // The Snow Forts, where the ways meet.
  at("snowForts", 2.5, -4.2),

  // The Town, in a shallow arc on its square, with a planter at each end.
  at("coffeeShop", -9.55, 1.3, 20, 1.28),
  at("nightClub", -6.6, 0.6),
  at("giftShop", -3.62, 1.3, -20, 1.28),
  at("cafeTable", -8.5, 3, 14),
  at("planter", -13.25, 1.8),
  at("planter", -0.45, 3.1),
  at("lampPost", -13, 0.8),
  at("lampPost", -0.6, 4.1),
  at("bench", -11.35, 2.75, 60),

  // The igloos, on both sides of a way of their own.
  at("igloo", -5.1, 13.2, 160),
  at("igloo", -2.4, 14, 185),
  at("igloo", 0.3, 13.4, 200),
  at("igloo", -5.7, 8.3, 20),
  at("igloo", -3, 8.9, 5),
  at("igloo", -0.3, 8.4, -15),
  at("snowman", 2.2, 12.5, 160),
  at("snowman", -8.1, 11.9, 25),
  at("lampPost", -4.2, 10.1),
  at("lampPost", 1.8, 9.4),

  // The Plaza, in an arc too, and the Pet Park behind on its left, with its gate where penguins go in.
  at("petPark", 9.2, -7.56),
  at("petGate", 9, -3.95),
  at("petShop", 6.5, 3, 26, 1.26),
  at("hotel", 9, 1.75, 13),
  at("mall", 11.8, 1.1, 3),
  at("theater", 15.4, 1.2, -6),
  at("pizzaParlor", 18.75, 2.55, -26, 1.28),
  at("planter", 4.9, 4.9),
  at("lampPost", 6.4, 5.9),
  at("lampPost", 19.4, 5.3),
  at("manhole", 9.4, 4.4, 20),
  at("pizzaTable", 15.8, 4.9, -8),
  at("bench", 13.5, 6.4, 180),
  at("arrowSign", 18.4, 6.7, 5),

  // The School and the Mine Shack on one yard, and the Skate Park by the sea.
  at("school", 15.95, -9.4, 22),
  at("mineShack", 19.6, -11.4, -14),
  at("skatePark", 23.6, -6.2, -16),
  // The yard's gate, with its fence along the back of the Plaza, and what lies about on the snow there.
  at("schoolGate", 14, -4, 270),
  at("ironFence", 14.95, -2.68, 4),
  at("ironFence", 16.45, -2.68, -4),
  at("ironFence", 17.95, -2.55, -6),
  at("oakTree", 14.35, -6.3, 20),
  at("picnicBlanket", 16.45, -3.62, -2),
  at("volleyball", 18.4, -3.62, -3),
  at("vegetableGarden", 19.65, -0.6, 8),
  at("washtub", 18.3, -0.9, 10),
  at("mineLantern", 21.3, -10.4, 20),
  at("stairRail", 18.6, -6.4, 90),
  at("arrowSign", 17.9, -10.9, -10),
  // The Dojo on its rock in the sea: DOJO and COURT in blender/models/dojoIsle.py say where on it. A walkway leads there.
  at("dojoIsle", 9.6, -23.3, -8),
  { ...at("dojo", 10.066, -26.617, -8), up: 1.03 },
  at("iceberg", 29, -16.5, -15),

  // The Cove in its bay on the east coast, down some steps from the forest, with the Surf Shop at the back of its deck.
  at("surfShop", 25.9, 4.9, -22),
  at("cove", 24.3, 8.6, 68),
  at("logSteps", 19.71, 8.55, 68),
  at("boulder", 15.1, 12.3, 30, 0.6),

  // The forest, with its cave in the middle of the way round.
  at("forestCave", 11.3, 11.5),
  at("stump", 8.5, 12.9),
  at("boulder", 11.9, 15.3, 20, 1.5),
  at("fallenLog", 13.6, 13.6, -24),
  at("boulder", 8.5, 11.6, 60, 0.7),
  at("bush", 14.3, 11.3, 20),
  at("boulder", 14.9, 15.8, 40, 0.9),
  ...[
    [7.9, 9.7],
    [9.4, 9.2],
    [10.8, 9.3],
    [12.2, 9.2],
    [13.5, 9.4],
    [14.9, 9.6],
    [4.4, 11.9],
    [6.3, 18.6],
    [9.4, 19.1],
    [12.6, 18.9],
    [13.9, 17.5],
    [3.6, 16.2],
    [17.9, 13.2],
    [18, 10],
  ].map(([x, z], i) => at("tallPine", x!, z!, i * 77, 0.9 + (i % 3) * 0.12)),

  // The Dock on the south-west shore.
  at("dock", -12, 15.6),
  at("arrowSign", -13.7, 10.9, 0),

  // Heaps of snow to slide down, on the banks by the ways to the Dock and into the forest, and west of the mountain.
  at("snowSlide", -17.1, 8, 90),
  at("snowSlide", 4.75, 13.4, 90),
  at("snowSlide", -20.4, -8, 270),

  ...SEA_ROCKS,

  // Bushes and rocks along the edges.
  at("bush", -14.3, 0.9, 0, 1.1),
  at("bush", -0.6, 1.6, 40),
  at("rockPile", -16.2, 6.2, 80),
  at("bush", 7.4, 0.4, 90),
  at("bush", 16.4, 9, 10),
  at("bush", -7.6, -2, 60, 0.9),
  at("boulder", -17.8, -3.4, 20),
  at("rockPile", 4.4, 7.4, 10, 0.8),
  at("bush", -13, 9.6, 30),
]

/**
 * What stands on the island only at Christmas, where it stood at the original's Christmas Party of 2008. What is there
 * otherwise makes way for it: see src/sim/town.ts.
 */
export const AT_CHRISTMAS: readonly Thing[] = [
  // In the Ski Village, between the chairlift and the Ski Lodge.
  at("giantSnowman", -9.05, -6.6),
  // In the middle of the forest, open to the way round it.
  at("logCabin", 11.35, 15.1),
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
  play("snowAngel", -16.2, 11.9, 10),
  play("snowAngel", -1.4, 6.7, -10),
  play("snowAngel", -16.6, -1.1, 0),
  play("snowball", 11, -15.6),
  play("snowball", -22.5, -10.8),
  play("crowd", -5.8, 3.75),
  shore("swim", 176),
  shore("swim", 143),
  shore("swim", 200),
  shore("shoreFishing", 184),
  shore("shoreFishing", 163),
  shore("shoreFishing", 191),
]
