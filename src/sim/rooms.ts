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
  arcade: { seconds: 25, pose: "play", bubble: "🕹️" },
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
  run: { seconds: 25, pose: "walk", bubble: "💦" },
  swim: { seconds: 30, pose: "sway", bubble: "🏊" },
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
export type HiddenRoom =
  "beacon" | "bookRoom" | "attic" | "commandRoom" | "danceLounge" | "boilerRoom" | "spa" | "rooftop" | "undergroundPool"

/** The room behind a building's front door has the building's own name. */
export type RoomName = ObjectType | HiddenRoom

/** A way to another room, with the words on its button. */
export interface Door {
  to: RoomName
  label: string
}

/** What the player can play, with the names. The first four are for two players, the others for one. */
export const GAMES = {
  chess: "Chess",
  checkers: "Checkers",
  frostyFour: "Frosty Four",
  mancala: "Mancala",
  snowInvaders: "Snow Invaders",
  starRun: "Star Run",
  coldFeet: "Cold Feet",
  nutsAndGears: "Nuts & Gears",
  coffeeCatch: "Coffee Catch",
  fishingHole: "Fishing Hole",
}

export type GameName = keyof typeof GAMES

interface RoomEntry {
  /** What penguins ask for at the counter. */
  order?: string
  /** Each visit follows one of these lists. */
  visits: Activity[][]
  /** What the player can play here. */
  games?: GameName[]
  /** The ways to other rooms, and the words on their buttons. The room's model marks where each is, in the same order. */
  doors?: Door[]
}

/** What goes on inside each room. Every building has one. */
export const ROOMS: Partial<Record<ObjectType, RoomEntry>> & Record<HiddenRoom, RoomEntry> = {
  coffeeShop: {
    order: "☕",
    games: ["chess", "checkers", "coffeeCatch"],
    doors: [{ to: "bookRoom", label: "Go upstairs" }],
    visits: [
      ["order", "drink"],
      ["chat", "order", "drink", "read"],
      ["order", "game"],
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
    doors: [{ to: "undergroundPool", label: "Into the cave" }],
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
    doors: [{ to: "commandRoom", label: "A loose panel?" }],
    visits: [
      ["order", "work"],
      ["call", "drink"],
      ["chat", "read"],
    ],
  },
  nightClub: {
    doors: [
      { to: "danceLounge", label: "Go upstairs" },
      { to: "boilerRoom", label: "A hollow speaker?" },
    ],
    visits: [
      ["dance", "drink"],
      ["dance", "chat", "dance"],
      ["sit", "dance"],
    ],
  },
  hotel: {
    order: "🔑",
    doors: [
      { to: "spa", label: "Lift to the spa" },
      { to: "rooftop", label: "Lift to the roof" },
    ],
    visits: [
      ["order", "sleep"],
      ["order", "eat"],
      ["chat", "order", "sit"],
    ],
  },
  skiLodge: {
    games: ["frostyFour", "fishingHole"],
    doors: [{ to: "attic", label: "Climb to the attic" }],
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
    doors: [{ to: "beacon", label: "Climb to the beacon" }],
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
  beacon: {
    doors: [{ to: "lighthouse", label: "Go back down" }],
    visits: [
      ["lookout", "browse"],
      ["browse", "sit", "lookout"],
      ["chat", "lookout"],
    ],
  },
  bookRoom: {
    games: ["mancala"],
    doors: [{ to: "coffeeShop", label: "Go downstairs" }],
    visits: [
      ["browse", "read"],
      ["study", "chat"],
      ["game", "read"],
    ],
  },
  attic: {
    doors: [{ to: "skiLodge", label: "Go back down" }],
    visits: [
      ["browse", "game"],
      ["read", "chat"],
      ["study", "browse"],
    ],
  },
  commandRoom: {
    doors: [{ to: "phoneOffice", label: "Back to the phones" }],
    visits: [
      ["tinker", "study", "tinker"],
      ["study", "chat"],
      ["work", "tinker"],
    ],
  },
  danceLounge: {
    games: ["snowInvaders", "starRun", "coldFeet", "nutsAndGears"],
    doors: [{ to: "nightClub", label: "Go downstairs" }],
    visits: [
      ["arcade", "drink"],
      ["throw", "chat", "arcade"],
      ["browse", "drink", "throw"],
    ],
  },
  boilerRoom: {
    doors: [
      { to: "nightClub", label: "Climb back up" },
      { to: "undergroundPool", label: "To the pool" },
    ],
    visits: [
      ["browse", "read"],
      ["tinker", "chat"],
      ["browse", "chat", "read"],
    ],
  },
  spa: {
    doors: [{ to: "hotel", label: "Back to the lobby" }],
    visits: [
      ["run", "sit"],
      ["dance", "run", "sleep"],
      ["train", "sit"],
      ["chat", "dance", "sleep"],
    ],
  },
  rooftop: {
    order: "🥤",
    doors: [{ to: "hotel", label: "Back to the lobby" }],
    visits: [
      ["swim", "sleep"],
      ["order", "drink"],
      ["chat", "swim", "sit"],
      ["play", "order", "drink"],
    ],
  },
  undergroundPool: {
    doors: [
      { to: "mineShack", label: "To the mine" },
      { to: "boilerRoom", label: "To the boiler room" },
    ],
    visits: [
      ["swim", "browse"],
      ["chat", "swim"],
      ["swim", "sit"],
    ],
  },
}

const HIDDEN_ROOM_TITLES: Record<HiddenRoom, string> = {
  beacon: "Beacon",
  bookRoom: "Book Room",
  attic: "Attic",
  commandRoom: "Command Room",
  danceLounge: "Dance Lounge",
  boilerRoom: "Boiler Room",
  spa: "Spa",
  rooftop: "Rooftop",
  undergroundPool: "Underground Pool",
}

export function roomTitle(room: RoomName): string {
  return room in HIDDEN_ROOM_TITLES ? HIDDEN_ROOM_TITLES[room as HiddenRoom] : catalogEntry(room as ObjectType).name
}
