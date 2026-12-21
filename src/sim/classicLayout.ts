import type { ObjectType } from "./catalog"
import type { Rotation } from "./grid"
import type { SavedObject } from "./save"

const at = (type: ObjectType, x: number, z: number, rotation: Rotation = 0): SavedObject => ({ type, x, z, rotation })

/** The forests that keep the areas apart, as x and z. */
// prettier-ignore
const PINE_TREES: readonly [x: number, z: number][] = [
  // Between the lighthouse, the ski village and the town.
  [7, 19], [9, 18], [8, 21], [10, 20], [9, 23], [11, 22], [7, 25], [10, 25], [8, 27], [11, 28],
  // Around the stadium and the dojo.
  [14, 12], [15, 14], [16, 11], [15, 10], [23, 9], [24, 11], [25, 10], [24, 14], [31, 10], [32, 11], [34, 11],
  // On both sides of the plaza.
  [25, 18], [24, 22], [25, 20], [25, 23], [25, 27], [36, 18], [36, 20], [35, 25],
  // The big one in the south.
  [23, 28], [24, 30], [26, 29], [28, 30], [30, 30], [25, 32], [27, 31], [29, 32], [31, 31], [31, 33], [23, 33],
  [24, 34], [26, 35], [28, 34], [30, 35], [27, 37], [22, 32], [22, 36], [24, 36], [29, 36], [32, 34], [26, 33],
]

/** Every building and outdoor place, about where it stood on the map of the original game. */
export const CLASSIC_LAYOUT: readonly SavedObject[] = [
  // The beach in the west, the dock south of it turned to face the sea, and the ski village at the foot of the mountain.
  at("lighthouse", 3, 17),
  at("dock", 3, 20, 3),
  at("sledMountain", 8, 11),
  at("skiLodge", 13, 18),
  at("phoneOffice", 17, 17),
  // The stadium, and the dojo up in the hills.
  at("iceRink", 18, 12),
  at("sportShop", 22, 12),
  at("dojo", 27, 9),
  at("snowForts", 21, 17),
  // The town, and the igloos south of it.
  at("coffeeShop", 13, 24),
  at("nightClub", 17, 23),
  at("giftShop", 22, 24),
  at("igloo", 14, 29),
  at("igloo", 17, 29),
  at("igloo", 20, 29),
  at("igloo", 15, 32),
  at("igloo", 18, 32),
  // The plaza.
  at("hotel", 27, 20),
  at("mall", 31, 20),
  at("petShop", 27, 25),
  at("theater", 30, 26),
  at("pizzaParlor", 36, 23),
  // North of it.
  at("petPark", 27, 13),
  at("school", 32, 13),
  at("mineShack", 37, 14),
  // The east coast.
  at("skatePark", 38, 18),
  at("surfShop", 38, 26),
  at("cove", 33, 30),
  at("iceberg", 38, 5),
  ...PINE_TREES.map(([x, z]) => at("pineTree", x, z)),
]
