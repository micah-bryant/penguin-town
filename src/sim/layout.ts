import type { ThingType } from "./catalog"
import { coastRadius } from "./coast"
import { round, smooth, type Spot, way } from "./shapes"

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
export type Play = "snowAngel" | "snowball" | "swim" | "shoreFishing"

export interface PlaySpot {
  type: Play
  /** Where on the snow, or on the edge of it for what is done facing the sea; and which way it faces. */
  x: number
  z: number
  turn: number
}

export const at = (type: ThingType, x: number, z: number, turn = 0, size = 1): Thing => ({ type, x, z, turn, size })

/** What a piece of ground looks like. A bank is a low heap of snow that penguins walk round; the rest is flat. */
type Look = "trodden" | "dirt" | "pavement" | "brick" | "road" | "deck" | "bank"

export interface Ground {
  look: Look
  outline: readonly Spot[]
}

export const ground = (look: Look, outline: readonly Spot[]): Ground => ({ look, outline })

/** The ways of trodden snow between the areas. */
export const WAYS: readonly Ground[] = [
  // From the Beach along the Town and past the Plaza to the Cove.
  ground("trodden", way("-18.5,2.6 -15.4,2.4 -12.6,5 -6.6,6.7 -1.4,5.2 2.4,2.6 6,5.6 12.5,6.6 17.6,6.5 20.2,6.2", 2.4)),
  ground("trodden", round([-18.3, 2.4], 2.9, 2.2)),
  // The Ski Village's clearing, with ways to the Beach, the Town and the stadium.
  ground("trodden", smooth("-12.6,-3.9 -9.4,-7.4 -5.8,-6.8 -5,-4.4 -7.4,-3 -10.4,-2.6")),
  ground("trodden", way("-15.6,2 -14.4,-1.4 -11.6,-3.2", 2)),
  ground("trodden", way("-6,-4 -2.6,-3 -0.6,-0.4 1.6,1.8", 2)),
  ground("trodden", way("-3.4,-3.4 -2.6,-6.4 -1.2,-8.4", 1.9)),
  // Where the ways meet, at the Snow Forts.
  ground("trodden", round([2.5, -3.4], 3.3, 4.2)),
  // Behind the Plaza, past the Pet Park, to the School.
  ground("trodden", way("4.6,-1 6.6,-3 10,-3.1 13,-3 14.8,-3.8", 1.9)),
  // From the School winding up to the walkway to the Dojo.
  ground("trodden", way("8.7,-17 8.8,-15 10.8,-13.2 12.6,-11.4 13.1,-8.6", 1.5)),
  // Down to the Dock, and to the igloos and round them.
  ground("trodden", way("-15.2,3 -14.8,8 -12.4,12", 2.3)),
  ground("trodden", way("-10.6,6 -9.6,9.6 -11.6,12", 2)),
  ground("trodden", way("-9.4,9.6 -6.6,10.6 -2.4,11.4 1.6,10.6 3,7.4 2.2,3", 2.1)),
  // Through the forest, round the clump in its middle.
  ground("trodden", way("8.4,6.4 6.7,9.4 7.4,13 10.8,15 14.6,13.4 15.8,10.2 17.6,7", 1.9)),
  ground("trodden", round([11.2, 13.2], 2.8, 1.6)),
  ground("trodden", way("3,9.6 5.2,10 7,9.4", 1.6)),
]

/** What is paved or bare. */
export const SQUARES: readonly Ground[] = [
  // The Town's square, and the bare earth below its steps.
  ground("dirt", round([-6.2, 6], 2.9, 1.3)),
  ground("pavement", smooth("-12,1.6 -9.6,-0.5 -6.6,-1.2 -3.6,-0.5 -1.2,1.6 -2,3.8 -4.6,5.1 -8.4,5.1 -11.2,3.8")),
  // The Plaza.
  ground("dirt", smooth("8.6,4.6 13,4.4 16.4,4.6 14.6,6.2 12.4,7.1 10.2,6.2")),
  ground(
    "pavement",
    smooth("5,2.8 6.4,0.2 9.4,-0.7 13,-1.3 17.4,-1 20.6,0.8 21.2,3 19.6,4.9 16.4,4.7 12.6,4.4 9.4,5.2 6.6,5"),
  ),
  // The School's yard: a road past the Mine Shack to the Skate Park, and the brick round before the School's steps.
  ground(
    "road",
    smooth("13.6,-5.4 15.6,-4 18.4,-3.9 20.2,-2.6 21.6,-2.4 20.6,-4.4 19.6,-6.6 20,-8.8 18.4,-9.2 17.2,-8"),
  ),
  ground("brick", round([16.7, -6.6], 1.35)),
  // The stadium's wooden deck.
  ground("deck", smooth("-5.4,-16.4 0.6,-17.2 6.6,-16.4 7,-12.4 6.4,-9.4 0.6,-8.9 -5.2,-9.4 -5.8,-12.4")),
]

/** The banks of snow between the ways, and how large the pines on each are. */
export const BANKS: readonly { outline: readonly Spot[]; apart?: number; sizes?: readonly [number, number] }[] = [
  // Between the Beach, the Town and the Dock.
  {
    outline: smooth("-19,6.4 -17.4,5 -16.4,6.4 -15.9,8.2 -16.2,11 -17.8,10.3 -19.3,8.5"),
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
  // On both sides of the Snow Forts.
  {
    outline: way("-0.4,-5.2 -0.3,-6.4 0.8,-7.4 3.4,-7.8", 0.9),
    apart: 0.85,
  },
  // Behind the School and the Mine Shack.
  {
    outline: smooth("13,-12.4 15.6,-12.4 17,-13.6 20.6,-13.6 19.4,-15 16,-15.6 13.6,-14.4"),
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
    outline: way("8.6,9.6 9.4,8.7 11.2,8.4 13.2,8.6 14.3,9.4", 1),
    sizes: [1, 1.7],
  },
  {
    outline: smooth("3.4,11.8 5.2,11.5 5.8,13.8 9.2,16 12.6,15.8 11.6,17.2 9,18 5.6,18.4 2.8,17"),
    sizes: [1, 1.8],
  },
  { outline: smooth("5.4,19.2 8,18.9 10.4,18.5 10,19.6 7.8,20.2 5.6,20"), apart: 0.85, sizes: [0.75, 1.05] },
  {
    outline: way("18.1,8.2 17.2,10.2 15.8,12.6 14.8,13.9", 1.1),
    sizes: [1, 1.6],
  },
]

/** The buildings and places, and everything else but the pines of the woods. */
export const PLACED: readonly Thing[] = [
  // The Beach in the west, with the Lighthouse at the water.
  at("lighthouse", -20.8, -0.6, 50),
  at("beachChair", -20.4, 2.6, 300),
  at("beachChair", -20, 3.6, 285),
  at("bucket", -19, 4.5, 20),
  at("driftwood", -20.6, 5.2, 35),
  at("beachRocks", -22.6, 4.2, 70),
  at("beachRocks", -20.6, 7.8, 50, 0.8),
  at("campfire", -17.6, 0.2),
  at("arrowSign", -16.6, 3.9, 10),

  // The Ski Village: the mountain, and the shops in an arc on its right, round an open middle. Its gate is on the way up
  // from the Beach.
  at("sledMountain", -14, -8.6, 12),
  at("skiLodge", -8.3, -9.4, 6),
  at("sportShop", -5.4, -8.7, -18),
  at("phoneOffice", -4.3, -5.7, -62),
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
  at("fishDogCart", 4, -16, -20),

  // The Snow Forts, where the ways meet.
  at("snowForts", 2.5, -4.2),

  // The Town, in a shallow arc on its square, with a planter at each end.
  at("coffeeShop", -9.8, 1.7, 24),
  at("nightClub", -6.6, 0.6),
  at("giftShop", -3.4, 1.7, -24),
  at("planter", -11.9, 2.7),
  at("planter", -1.4, 2.7),
  at("lampPost", -11, 4.1),
  at("lampPost", -2.2, 4.1),
  at("bench", -11.8, 1.1, 290),

  // The igloos, on both sides of a way of their own.
  at("igloo", -5.6, 13.2, 160),
  at("igloo", -2.4, 14, 185),
  at("igloo", 0.8, 13.4, 200),
  at("igloo", -6.2, 8.2, 20),
  at("igloo", -3, 8.9, 5),
  at("igloo", 0.2, 8.3, -15),
  at("snowman", 2.2, 12.5, 160),
  at("snowman", -8.1, 11.9, 25),
  at("lampPost", -4.2, 10.1),
  at("lampPost", 1.8, 9.4),

  // The Plaza, in an arc too, and the Pet Park behind on its left.
  at("petPark", 9.3, -7.4),
  at("petShop", 6.8, 2.2, 28),
  at("hotel", 9, 0.9, 13),
  at("mall", 11.8, 0.2, 3),
  at("theater", 15.4, 0.3, -6),
  at("pizzaParlor", 18.9, 1.8, -26),
  at("planter", 5.2, 3.6),
  at("lampPost", 6.4, 5),
  at("lampPost", 19, 4.4),
  at("manhole", 9.6, 3.6, 20),
  at("bench", 13.5, 5.6, 180),

  // The School and the Mine Shack on one yard, and the Skate Park by the sea.
  at("school", 15.95, -9.4, 22),
  at("mineShack", 19.6, -11.4, -14),
  at("skatePark", 23.6, -6.2, -16),
  // The yard's gate, with its fence along the back of the Plaza, and what lies about on the snow there.
  at("schoolGate", 13, -3, 270),
  at("ironFence", 14.2, -1.95, 4),
  at("ironFence", 15.7, -1.95, -4),
  at("ironFence", 17.2, -1.8, -7),
  at("oakTree", 14.2, -6.2, 20),
  at("picnicBlanket", 15.4, -2.86, -2),
  at("volleyball", 17.4, -2.95, -3),
  at("vegetableGarden", 19.65, -0.6, 8),
  at("washtub", 18.3, -0.9, 10),
  at("mineLantern", 21.3, -10.4, 20),
  at("stairRail", 17.6, -5.6, 90),
  at("arrowSign", 18.2, -7.6, -10),
  // The Dojo on its rock in the sea: DOJO and COURT in blender/models/dojoIsle.py say where on it. A walkway leads there.
  at("dojoIsle", 9.6, -23.3, -8),
  { ...at("dojo", 10.066, -26.617, -8), up: 1.03 },
  at("iceberg", 29, -16.5, -15),

  // The Cove on the east coast, down some steps from the forest, with the Surf Shop beside it.
  at("surfShop", 23.5, -0.5, -62),
  at("cove", 22.7, 5.5, 60),
  at("logSteps", 18, 6, 90),
  at("boulder", 15.3, 11.2, 30, 0.7),

  // The forest, with its cave in the middle of the way round.
  at("forestCave", 11.3, 10.6),
  at("stump", 8.6, 12),
  at("fallenLog", 13.3, 12.8, -30),
  at("boulder", 8.6, 10.6, 60, 0.7),
  at("bush", 14.2, 10.4, 20),
  at("rockPile", 8.2, 15.4, 40),
  ...[
    [8, 8.4],
    [14.7, 8.7],
    [4.4, 11.9],
    [7.2, 16.2],
    [10.2, 16.6],
    [12.6, 16],
    [3.6, 16.2],
    [16.6, 11.2],
    [17.6, 8.6],
  ].map(([x, z], i) => at("tallPine", x!, z!, i * 77, 0.9 + (i % 3) * 0.12)),

  // The Dock on the south-west shore.
  at("dock", -12, 15.6),
  at("arrowSign", -13.7, 10.9, 0),

  // Heaps of snow to slide down, on the banks by the ways to the Dock and into the forest, and west of the mountain.
  at("snowSlide", -17.1, 8, 90),
  at("snowSlide", 4.75, 13.4, 90),
  at("snowSlide", -20.4, -8, 270),

  // Bushes and rocks along the edges.
  at("bush", -12.8, 0.4, 0, 1.1),
  at("bush", -0.6, 1.6, 40),
  at("rockPile", -16.2, 6.2, 80),
  at("bush", 5.1, 1.7, 90),
  at("bush", 17.2, 7.8, 10),
  at("bush", -7.6, -2, 60, 0.9),
  at("boulder", -17.8, -3.4, 20),
  at("rockPile", 4.4, 7.4, 10, 0.8),
  at("bush", -13, 9.6, 30),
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
  play("snowball", 3.5, 1.7),
  play("snowball", -22.5, -10.8),
  shore("swim", 176),
  shore("swim", 143),
  shore("swim", 200),
  shore("shoreFishing", 184),
  shore("shoreFishing", 163),
  shore("shoreFishing", 191),
]
