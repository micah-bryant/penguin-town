import type { ObjectType } from "./catalog"
import type { SavedObject } from "./save"

const at = (type: ObjectType, x: number, z: number): SavedObject => ({ type, x, z, rotation: 0, level: 1 })

/** Every building and outdoor place, about where it stood on the map of the original game. */
export const CLASSIC_LAYOUT: readonly SavedObject[] = [
  // The beach in the west, and the ski village around the mountain.
  at("lighthouse", 3, 16),
  at("sledMountain", 6, 9),
  at("skiLodge", 11, 11),
  at("phoneOffice", 14, 12),
  // The stadium, with the dojo up in the hills behind it.
  at("iceRink", 12, 7),
  at("sportShop", 16, 9),
  at("dojo", 17, 6),
  // The town, and the igloos south of it.
  at("coffeeShop", 8, 16),
  at("nightClub", 11, 15),
  at("giftShop", 15, 16),
  at("igloo", 8, 20),
  at("igloo", 11, 20),
  at("igloo", 14, 20),
  at("igloo", 10, 23),
  at("igloo", 13, 23),
  // The plaza.
  at("petShop", 18, 15),
  at("theater", 21, 14),
  at("pizzaParlor", 26, 15),
  at("hotel", 18, 19),
  at("mall", 21, 19),
  // The school, the mine, and the cove in the east.
  at("school", 19, 10),
  at("mineShack", 24, 11),
  at("surfShop", 27, 18),
  // Outdoors.
  at("snowForts", 16, 11),
  at("petPark", 16, 21),
  at("cove", 21, 22),
  at("skatePark", 4, 18),
  at("iceberg", 26, 2),
]
