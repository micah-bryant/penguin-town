import { catalogEntry, type ObjectType } from "./catalog"
import type { Pose } from "./pose"

export type Item = "pizza" | "mug" | "tube" | "guitar" | "tuba" | "maracas"

interface ActivityEntry {
  seconds: number
  pose: Pose
  /** Shown above the penguin when it starts. */
  bubble?: string
  /** What it has with it. */
  item?: Item
  /** Tiles per second, for sliding there in a straight line from one of the room's starting points. */
  glide?: number
  /** Has a fence around it, so penguins also leave through a starting point. */
  fenced?: true
}

/** Everything penguins do indoors. The scripts in blender/rooms mark where, using the same names. */
const ACTIVITIES = {
  order: { seconds: 4, pose: "stand" },
  eat: { seconds: 30, pose: "eat", item: "pizza" },
  drink: { seconds: 20, pose: "drink", item: "mug" },
  browse: { seconds: 5, pose: "stand" },
  sit: { seconds: 16, pose: "sit" },
  read: { seconds: 25, pose: "sit", bubble: "📖" },
  game: { seconds: 30, pose: "sit", bubble: "🎲" },
  call: { seconds: 12, pose: "stand", bubble: "☎️" },
  work: { seconds: 30, pose: "sit", bubble: "☎️" },
  tinker: { seconds: 20, pose: "play", bubble: "🔧" },
  study: { seconds: 35, pose: "sit", bubble: "✏️" },
  watch: { seconds: 35, pose: "sit", bubble: "👏" },
  lookout: { seconds: 15, pose: "stand", bubble: "🔭" },
  sleep: { seconds: 30, pose: "doze", bubble: "💤" },
  pet: { seconds: 12, pose: "pet", bubble: "❤️" },
  play: { seconds: 25, pose: "play", bubble: "🎵" },
  drum: { seconds: 30, pose: "play", bubble: "🥁" },
  sing: { seconds: 25, pose: "sway", bubble: "🎤" },
  guitar: { seconds: 35, pose: "strum", bubble: "🎸", item: "guitar" },
  tuba: { seconds: 30, pose: "blow", bubble: "🎶", item: "tuba" },
  maracas: { seconds: 30, pose: "shake", bubble: "🎶", item: "maracas" },
  chat: { seconds: 10, pose: "stand", bubble: "💬" },
  dance: { seconds: 24, pose: "dance", bubble: "🎵" },
  throw: { seconds: 15, pose: "throw" },
  train: { seconds: 18, pose: "swing", bubble: "💪" },
  mine: { seconds: 16, pose: "swing", bubble: "💎" },
  ride: { seconds: 20, pose: "pedal", bubble: "💪" },
  /** One glide across the ice to another mark. Visits list it many times, so penguins keep skating. */
  skate: { seconds: 0.2, pose: "skate", glide: 2.6, fenced: true },
  slide: { seconds: 1, pose: "sit", item: "tube", glide: 4 },
  /** These two belong to the room: they stay where they are. */
  staff: { seconds: Infinity, pose: "stand" },
  act: { seconds: Infinity, pose: "sway" },
} satisfies Record<string, ActivityEntry>

export type Activity = keyof typeof ACTIVITIES

export function activityEntry(activity: Activity): ActivityEntry {
  return ACTIVITIES[activity]
}

/** Rooms that are reached from inside another one. */
export type HiddenRoom = "lampRoom" | "readingLoft" | "bunkRoom" | "workshop"

/** The room behind a building's front door has the building's own name. */
export type RoomName = ObjectType | HiddenRoom

interface RoomEntry {
  /** What penguins ask for at the counter. */
  order?: string
  /** Each visit follows one of these lists. */
  visits: Activity[][]
  /** Has a table where the player can play Frosty Four. */
  hasTable?: true
  /** The way to another room, and the words on its button. The room's model marks where it is. */
  door?: { to: RoomName; label: string }
}

/** What goes on inside each room. Every building has one. */
export const ROOMS: Partial<Record<ObjectType, RoomEntry>> & Record<HiddenRoom, RoomEntry> = {
  coffeeShop: {
    order: "☕",
    door: { to: "readingLoft", label: "Go upstairs" },
    visits: [
      ["order", "drink"],
      ["chat", "order", "drink", "read"],
    ],
  },
  pizzaParlor: {
    order: "🍕",
    visits: [
      ["order", "eat"],
      ["order", "eat"],
      ["chat", "order", "eat", "play"],
    ],
  },
  surfShop: {
    order: "🥤",
    visits: [
      ["order", "drink"],
      ["browse", "chat", "sleep"],
    ],
  },
  giftShop: {
    order: "🎁",
    visits: [
      ["browse", "browse", "order"],
      ["browse", "chat", "dance"],
      ["sit", "browse", "order"],
    ],
  },
  sportShop: {
    order: "🏂",
    visits: [
      ["browse", "order"],
      ["browse", "ride"],
      ["browse", "chat", "sit"],
    ],
  },
  mineShack: {
    visits: [
      ["mine", "chat", "mine"],
      ["mine", "sit"],
      ["call", "mine"],
    ],
  },
  petShop: {
    order: "🐾",
    visits: [
      ["pet", "chat", "pet"],
      ["browse", "order"],
      ["pet", "order"],
    ],
  },
  phoneOffice: {
    order: "❓",
    door: { to: "workshop", label: "A loose panel?" },
    visits: [
      ["order", "work"],
      ["call", "drink"],
      ["chat", "read"],
    ],
  },
  nightClub: {
    visits: [
      ["dance", "drink"],
      ["dance", "chat", "dance"],
      ["sit", "dance"],
    ],
  },
  hotel: {
    order: "🔑",
    visits: [
      ["order", "sleep"],
      ["order", "eat"],
      ["chat", "order", "sit"],
    ],
  },
  skiLodge: {
    hasTable: true,
    door: { to: "bunkRoom", label: "Climb the ladder" },
    visits: [
      ["sit", "game"],
      ["read", "chat", "game"],
      ["work", "read"],
    ],
  },
  mall: {
    order: "🛍️",
    visits: [["browse", "browse", "order"], ["browse", "chat", "eat"], ["eat"]],
  },
  theater: { visits: [["watch"], ["chat", "watch"]] },
  igloo: {
    visits: [
      ["eat", "sit"],
      ["dance", "sleep"],
      ["sit", "dance"],
    ],
  },
  iceRink: {
    order: "🍿",
    visits: [
      Array<Activity>(40).fill("skate"),
      ["chat", "order", "watch"],
      [...Array<Activity>(20).fill("skate"), "watch"],
    ],
  },
  school: {
    order: "🍕",
    visits: [["study", "order", "eat"], ["study"], ["chat", "study"]],
  },
  dojo: {
    visits: [
      ["train", "chat", "sit"],
      ["train", "train"],
    ],
  },
  sledMountain: {
    visits: [
      ["slide", "throw", "slide", "sit"],
      ["chat", "throw", "slide"],
      ["slide", "throw"],
    ],
  },
  lighthouse: {
    door: { to: "lampRoom", label: "Climb to the lamp" },
    visits: [
      ["watch"],
      ["chat", "watch"],
      ["lookout", "watch"],
      ["play"],
      ["drum"],
      ["sing"],
      ["guitar"],
      ["guitar", "watch"],
      ["tuba"],
      ["maracas"],
    ],
  },
  lampRoom: {
    door: { to: "lighthouse", label: "Go back down" },
    visits: [
      ["lookout", "drink"],
      ["study", "lookout"],
      ["chat", "read"],
    ],
  },
  readingLoft: {
    door: { to: "coffeeShop", label: "Go downstairs" },
    visits: [
      ["browse", "read"],
      ["drink", "chat"],
      ["game", "browse", "read"],
    ],
  },
  bunkRoom: {
    door: { to: "skiLodge", label: "Go back down" },
    visits: [["sleep"], ["browse", "game"], ["chat", "read", "sleep"]],
  },
  workshop: {
    door: { to: "phoneOffice", label: "Back to the phones" },
    visits: [
      ["tinker", "study", "tinker"],
      ["browse", "tinker"],
      ["chat", "drink"],
    ],
  },
}

const HIDDEN_ROOM_TITLES: Record<HiddenRoom, string> = {
  lampRoom: "Lamp Room",
  readingLoft: "Reading Loft",
  bunkRoom: "Bunk Room",
  workshop: "Secret Workshop",
}

export function roomTitle(room: RoomName): string {
  return room in HIDDEN_ROOM_TITLES ? HIDDEN_ROOM_TITLES[room as HiddenRoom] : catalogEntry(room as ObjectType).name
}
