import { catalogEntry, type ThingType } from "./catalog"
import type { Pace } from "./pace"
import type { Costume, Headcount, Gear } from "./plan"
import { CART } from "./mineCart"
import {
  DRESSING,
  FLIGHT,
  HELMET,
  HONOR,
  HOOPS,
  LID,
  LIGHTS,
  MOPPING,
  type Pose,
  RACE,
  RUMMAGE,
  SHOVELING,
  SPYING,
  STOKING,
  SURFING,
  SWITCH,
  WINCH,
} from "./pose"

interface ActivityEntry {
  /** How long it lasts. What is `forTwo` lasts as long as MEETINGS says, once both are there. */
  seconds: number
  pose: Pose
  /** What it thinks of when it starts, where one can't see that from what it does: see thoughts.ts. */
  bubble?: string
  /** How penguins get there, if not as they usually walk in that room. */
  pace?: Pace
  /** All in the room who do this keep the same time. */
  inTime?: true
  /** Done by two who face each other, or are beside each other: see MEETINGS. */
  forTwo?: true | "beside"
  /** What the other one of the two does, if not the same. */
  other?: string
  /** What it does between two songs at a concert. */
  between?: Pose
  /** With a pet in its lap. */
  lap?: true
  /** It hops into its seat and out again, over the side of that. */
  hops?: true
  /** The color of what it has or stirs up. */
  color?: number
  /** What it has on all the time. */
  wears?: Costume
  /** What it has with it, which it already carries on the way there. */
  gear?: Gear
  /** Whether it goes home with that. */
  takesHome?: true
}

const SAND = 0xd9b468
const EARTH = 0x7a5a50

/** Everything penguins do indoors. The scripts in blender/rooms mark where, using the same names. */
const ACTIVITIES = {
  order: { seconds: 4, pose: "stand" },
  eat: { seconds: 60, pose: "eat", gear: "pizza" },
  drink: { seconds: 20, pose: "drink", gear: "mug" },
  smoothie: { seconds: 20, pose: "drink", bubble: "🥤" },
  buyLunch: { seconds: 4, pose: "stand", bubble: "🍔" },
  lunch: { seconds: 35, pose: "munch", gear: "tray" },
  browse: { seconds: 9, pose: "stand" },
  tryHat: { seconds: 30, pose: "fit", forTwo: true },
  balloon: { seconds: 20, pose: "stand", gear: "balloon", takesHome: true },
  parcels: { seconds: 24, pose: "sit", gear: "parcels", takesHome: true },
  sit: { seconds: 30, pose: "sit" },
  read: { seconds: 45, pose: "read" },
  /** Gets a newspaper at the news desk: see press.ts. */
  paper: { seconds: 20, pose: "stand", bubble: "📰" },
  /** Listens to a story: see story.ts. */
  listen: { seconds: 60, pose: "sit" },
  news: { seconds: 30, pose: "share", forTwo: true },
  game: { seconds: 40, pose: "ponder", forTwo: true },
  toast: { seconds: 36, pose: "toast", forTwo: "beside" },
  call: { seconds: 12, pose: "stand" },
  /** At a desk of the Phone Office: see office.ts. */
  desk: { seconds: 32, pose: "phone" },
  vend: { seconds: 6, pose: "stand", bubble: "☕" },
  work: { seconds: 30, pose: "sit" },
  tinker: { seconds: 20, pose: "play" },
  arcade: { seconds: 25, pose: "play", forTwo: "beside", other: "cheerOn" },
  cheerOn: { seconds: 25, pose: "talk", forTwo: "beside", other: "arcade" },
  study: { seconds: 35, pose: "sit" },
  watch: { seconds: 35, pose: "sit", between: "clap" },
  lookout: { seconds: 25, pose: "stand" },
  sleep: { seconds: 45, pose: "doze", bubble: "💤" },
  /** In a bed. */
  nap: { seconds: 45, pose: "nap", bubble: "💤", hops: true },
  hammock: { seconds: 32, pose: "nap", bubble: "💤", hops: true },
  pet: { seconds: 12, pose: "pet", bubble: "❤️" },
  /** A ball for a pet on the play floor, which brings it back: see ball.ts. */
  fetch: { seconds: 20, pose: "stand", gear: "ball", takesHome: true },
  cuddle: { seconds: 20, pose: "sit", bubble: "❤️", lap: true },
  play: { seconds: 25, pose: "play", inTime: true, between: "bow" },
  drum: { seconds: 30, pose: "play", gear: "drumsticks", inTime: true, between: "bow", takesHome: true },
  sing: { seconds: 25, pose: "sway", inTime: true, between: "bow" },
  guitar: { seconds: 35, pose: "strum", gear: "guitar", inTime: true, between: "bow", takesHome: true },
  tuba: { seconds: 30, pose: "blow", gear: "tuba", inTime: true, between: "bow", takesHome: true },
  maracas: { seconds: 30, pose: "shake", gear: "maracas", inTime: true, between: "bow", takesHome: true },
  chat: { seconds: 16, pose: "chat", forTwo: true },
  dance: { seconds: 24, pose: "dance", inTime: true, between: "wave" },
  throw: { pace: "run", seconds: 24, pose: "throw", forTwo: "beside" },
  /** Watching the dancers of the Night Club through a window in the floor. */
  lookDown: { seconds: 16, pose: "stoop" },
  can: { seconds: 14, pose: "getCan", bubble: "🥤" },
  train: { seconds: 18, pose: "swing" },
  duel: { seconds: 30, pose: "duel", forTwo: true },
  /** Bowing before a great door of the Dojo, which opens for that: see src/render/dojo.ts. */
  honor: { seconds: HONOR.lasts, pose: "honor" },
  experiment: { seconds: 32, pose: "mix" },
  gadget: { seconds: 20, pose: "propel" },
  exercise: { seconds: 32, pose: "aerobics", inTime: true },
  sprint: { seconds: 20, pose: "sprint" },
  press: { seconds: 18, pose: "press" },
  television: { seconds: 36, pose: "laugh", inTime: true },
  salon: { seconds: 25, pose: "sit" },
  shower: { seconds: 20, pose: "sway" },
  photograph: { seconds: 27, pose: "photo", inTime: true },
  announce: { seconds: 14, pose: "talk" },
  mine: { seconds: 16, pose: "drill", gear: "jackhammer", wears: "miner" },
  /** Tips what it has found into a bin. */
  tip: { seconds: 2.4, pose: "stand", gear: "amber", wears: "miner" },
  /** Into the mountain and back: see mineCart.ts. */
  cartRide: { seconds: CART.lasts, pose: "sit", hops: true, wears: "miner" },
  /** At the trough with the helmets of the Cave Mine: see caveMine.ts. */
  helmet: { seconds: HELMET.lasts, pose: "stand" },
  /** Digs in the earth with what stands there. */
  shovel: { seconds: SHOVELING.load * SHOVELING.loads, pose: "shovel", wears: "digger", color: EARTH },
  hammer: { seconds: 28, pose: "drill", gear: "jackhammer", wears: "digger" },
  /** Has found amber, and brings it to the cart. */
  stash: { seconds: 2.4, pose: "stand", gear: "amber", wears: "digger" },
  winch: { seconds: WINCH.lasts, pose: "crank", wears: "digger" },
  /** Stands in the light and looks up. */
  bask: { seconds: 36, pose: "gaze" },
  ride: { pace: "run", seconds: RACE.lasts, pose: "race", forTwo: "beside" },
  /** At the basketball hoop: see hoops.ts. */
  hoops: { pace: "run", seconds: HOOPS.turns * HOOPS.lasts, pose: "hoops", forTwo: "beside" },
  /** At the fitting rooms: see fittingRooms.ts. */
  change: { seconds: DRESSING.turns * DRESSING.lasts, pose: "dress", forTwo: "beside" },
  /** Alone behind the curtain of a changing room: see fittingRooms.ts. */
  tryOn: { seconds: 9, pose: "stand" },
  /** Looking into a chest, which opens for that. */
  treasure: { seconds: LID.lasts, pose: "stoop" },
  /** At the boiler, one with a shovel and one at the gauge: see boilerRoom.ts. */
  stoke: {
    pace: "run",
    seconds: STOKING.rounds * STOKING.round,
    pose: "stoke",
    forTwo: "beside",
    other: "gauge",
  },
  gauge: {
    seconds: STOKING.rounds * STOKING.round,
    pose: "peek",
    forTwo: "beside",
    other: "stoke",
  },
  /** At a stove, tossing a pancake now and then. */
  fry: { seconds: 22, pose: "fry" },
  /** Looking into a fridge, which opens for that: see src/render/igloo.ts. */
  fridge: { seconds: LID.lasts, pose: "stoop" },
  mop: { seconds: MOPPING.lasts, pose: "mop" },
  /** Looking for an old paper in a drawer, to take it to where that is read. */
  rummage: { seconds: RUMMAGE.lasts, pose: "decorate", gear: "newspaper" },
  oldNews: { seconds: 25, pose: "read", gear: "newspaper" },
  rockingHorse: { seconds: 30, pose: "rock", hops: true },
  /** Over a treasure map, wondering where its trail leads. */
  treasureMap: { seconds: 40, pose: "plot", forTwo: "beside" },
  /** Up a rope ladder, looking out through a spyglass: see rigging.ts. */
  crowsNest: { seconds: SPYING.lasts, pose: "spyglass", wears: "bandana" },
  sled: { seconds: 24, pose: "steer", hops: true },
  /** In a swim ring, over whose side one hops. */
  swimRing: { seconds: 30, pose: "sit", hops: true },
  swim: { seconds: 30, pose: "sway", hops: true },
  /** To and fro in a lane of a pool, after waiting a while for somebody to race against. */
  lengths: { seconds: 12, pose: "stand" },
  /** Through a telescope that one has to step up to. */
  stargaze: { seconds: 20, pose: "stand", hops: true },
  /** Round the Beacon with a jet pack: see beacon.ts. */
  fly: { seconds: FLIGHT.lasts, pose: "stand" },
  /** Turning its great light off for a while. */
  switch: { seconds: SWITCH.lasts, pose: "switch" },
  /** At the box with the lights of the Theater's stage: see src/render/theater.ts. */
  lights: { seconds: LIGHTS.lasts, pose: "dim" },
  /** A surfing lesson on the sand: see surfing.ts. */
  surf: { pace: "run", seconds: SURFING.ends, pose: "stand", inTime: true, color: SAND },
  /** Under a bar that goes lower and lower: see limbo.ts. */
  limbo: { seconds: 60, pose: "limbo", forTwo: "beside" },
  dig: { seconds: 26, pose: "dig", forTwo: "beside", other: "build", color: SAND },
  build: { seconds: 26, pose: "decorate", forTwo: "beside", other: "dig" },
  wax: { seconds: 14, pose: "wash", color: 0xf07ab8 },
  /** These belong to the room: they stay where they are. */
  staff: { seconds: Infinity, pose: "stand" },
  act: { seconds: Infinity, pose: "stand", inTime: true },
  snowman: { seconds: Infinity, pose: "stand", inTime: true, wears: "snowman" },
  /** Plays the piano to that, in the pit before the stage. */
  pianist: { seconds: Infinity, pose: "piano", inTime: true },
  guard: { seconds: Infinity, pose: "sit" },
  /** The guard of a cell and the one inside: see cell.ts. */
  jailer: { seconds: Infinity, pose: "sit" },
  prisoner: { seconds: Infinity, pose: "stand" },
  teach: { seconds: Infinity, pose: "lecture" },
  coach: { seconds: Infinity, pose: "lecture", inTime: true },
  model: { seconds: Infinity, pose: "stand", inTime: true },
  style: { seconds: Infinity, pose: "stand" },
  shampoo: { seconds: Infinity, pose: "stand" },
  lead: { seconds: Infinity, pose: "aerobics", inTime: true },
  master: { seconds: Infinity, pose: "teach" },
  /** Comes and goes by a door of its own: see fishing.ts. */
  fisher: { seconds: Infinity, pose: "show", gear: "catch" },
  operator: { seconds: Infinity, pose: "phone" },
  typist: { seconds: Infinity, pose: "phone" },
  boss: { seconds: Infinity, pose: "doze", bubble: "☎️" },
  messenger: { seconds: Infinity, pose: "stand", wears: "bellhop" },
  cook: { seconds: Infinity, pose: "cook", gear: "peel" },
  barista: { seconds: Infinity, pose: "brew", gear: "cups", wears: "coffeeApron" },
  mixer: { seconds: Infinity, pose: "blend", wears: "coffeeApron" },
  wait: { seconds: Infinity, pose: "stand", wears: "apron" },
  editor: { seconds: Infinity, pose: "type" },
  tell: { seconds: Infinity, pose: "tell" },
  /** Steering a ship, whose wheel turns for that. */
  helm: { seconds: Infinity, pose: "helm", wears: "tricorn" },
  bellhop: { seconds: Infinity, pose: "stand", gear: "luggage", wears: "bellhop" },
} satisfies Record<string, ActivityEntry>

export type Activity = keyof typeof ACTIVITIES

export function activityEntry(activity: Activity): ActivityEntry {
  return ACTIVITIES[activity]
}

/** Rooms that are reached from inside another one. */
export type HiddenRoom =
  | "beacon"
  | "bookRoom"
  | "attic"
  | "commandRoom"
  | "danceLounge"
  | "boilerRoom"
  | "spa"
  | "rooftop"
  | "undergroundPool"
  | "caveMine"

/** The room behind a building's front door has the building's own name. */
export type RoomName = ThingType | HiddenRoom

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
  aDarkRoom: "A Dark Room",
}

export type GameName = keyof typeof GAMES

export interface RoomEntry {
  /** How many penguins are in the room, besides those who belong there. */
  headcount: Headcount
  /** How penguins get about in it, if not at a walk. */
  pace?: Pace
  /** What penguins ask for at the counter. */
  order?: string
  /** Lit by lamps only, as nobody dances by daylight. */
  isDark?: true
  /** Its aisle goes up and down by escalators. */
  hasEscalators?: true
  /** Somebody brings pizza or coffee to the tables, and nobody eats or drinks before that. */
  hasWaiter?: true
  /** Those who `study` there do so together, with somebody who `teach`es. Only in a class do paper planes fly. */
  hasLessons?: "class" | "briefing"
  /** What goes on there for those who `watch`. */
  program?: "play" | "show"
  /** Those who make music there play songs together, for those who watch. */
  hasConcerts?: true
  /** Those who play a `game` drop discs into a board of four in a row. */
  hasFourInARow?: true
  /** Two throw at its targets against each other, and games are played at its machines: see lounge.ts. */
  hasMatches?: true
  /** Whoever has been at the counter leaves with a pet, and the others are looked after: see petShop.ts. */
  sellsPets?: true
  /** Its walls go up so high that the view has to be farther off, and less from above, to show all of them. */
  isHigh?: true
  /** In the open air there is something to see all around, so the room's model is larger than the room itself: how far that goes to the
   * side and to the front, in tiles, for the view to fit it. And the color of the sky, high up. */
  outdoors?: { side: number; front: number; sky: number }
  /** How far the room itself goes to the side, in tiles, if something sticks out farther at its right, for the view to fit it. */
  side?: number
  /** Each visit follows one of these lists. */
  visits: Activity[][]
  /** The ways to other rooms, and the words on their buttons. The room's model marks each by the other room's name. */
  doors?: Door[]
}

/** What goes on inside each room. Every building has one. */
export const ROOMS: Partial<Record<ThingType, RoomEntry>> & Record<HiddenRoom, RoomEntry> = {
  coffeeShop: {
    headcount: [9, 15],
    order: "☕",
    hasWaiter: true,
    doors: [{ to: "bookRoom", label: "Go upstairs" }],
    visits: [
      ["order", "drink"],
      ["chat", "order", "drink", "news"],
      ["order", "drink", "game"],
      ["smoothie", "game"],
      ["news", "smoothie"],
      ["smoothie", "read"],
    ],
  },
  pizzaParlor: {
    headcount: [8, 13],
    order: "🍕",
    hasWaiter: true,
    hasConcerts: true,
    visits: [
      ["order", "eat"],
      ["order", "eat", "watch"],
      ["sing", "order", "eat"],
      ["chat", "play"],
      ["play", "watch"],
      ["watch", "chat", "sing"],
    ],
  },
  surfShop: {
    headcount: [6, 10],
    order: "🥤",
    visits: [
      ["surf", "order", "drink"],
      ["surf", "hammock"],
      ["limbo", "order", "drink"],
      ["browse", "chat", "limbo"],
      ["wax", "surf"],
      ["dig", "limbo"],
      ["browse", "build", "hammock"],
    ],
  },
  giftShop: {
    headcount: [7, 12],
    order: "🎁",
    program: "show",
    visits: [
      ["browse", "watch", "order"],
      ["treasure", "chat", "photograph"],
      ["salon", "browse", "order"],
      ["browse", "tryOn", "order"],
      ["tryOn", "watch", "order"],
      ["watch", "treasure"],
      ["sit", "order"],
    ],
  },
  sportShop: {
    headcount: [8, 13],
    order: "🏂",
    visits: [
      ["browse", "change", "order"],
      ["hoops", "browse"],
      ["ride", "hoops"],
      ["sled", "change", "order"],
      ["chat", "ride", "swimRing"],
    ],
  },
  mineShack: {
    headcount: [5, 9],
    doors: [
      { to: "undergroundPool", label: "Into the cave" },
      { to: "caveMine", label: "Down into the mine" },
    ],
    visits: [
      ["mine", "tip", "chat"],
      ["mine", "tip", "sit"],
      ["cartRide", "mine", "tip"],
      ["call", "cartRide", "chat"],
    ],
  },
  petShop: {
    headcount: [4, 7],
    pace: "stroll",
    order: "🐾",
    sellsPets: true,
    visits: [
      ["pet", "chat", "pet"],
      ["browse", "pet", "order"],
      ["cuddle", "browse"],
      ["pet", "cuddle", "order"],
      ["browse", "fetch"],
    ],
  },
  phoneOffice: {
    headcount: [6, 11],
    order: "❓",
    doors: [{ to: "commandRoom", label: "A loose panel?" }],
    visits: [
      ["order", "desk"],
      ["desk", "vend", "drink"],
      ["call", "desk"],
      ["order", "sit", "chat"],
      ["chat", "vend", "drink"],
      ["desk", "read"],
    ],
  },
  nightClub: {
    headcount: [12, 18],
    isDark: true,
    doors: [
      { to: "danceLounge", label: "Go upstairs" },
      { to: "boilerRoom", label: "A hollow speaker?" },
    ],
    visits: [
      ["dance", "dance", "drink"],
      ["dance", "chat", "dance"],
      ["sit", "dance", "dance"],
      ["dance", "dance"],
    ],
  },
  hotel: {
    headcount: [6, 11],
    order: "🔑",
    doors: [
      { to: "spa", label: "Lift to the spa" },
      { to: "rooftop", label: "Lift to the roof" },
    ],
    visits: [
      ["order", "pet", "drink"],
      ["order", "sit", "drink"],
      ["chat", "order", "sit"],
      ["pet", "sit"],
    ],
  },
  skiLodge: {
    headcount: [8, 13],
    pace: "stroll",
    hasFourInARow: true,
    doors: [{ to: "attic", label: "Climb to the attic" }],
    visits: [
      ["sit", "game"],
      ["read", "chat", "game"],
      ["work", "read"],
      ["toast", "sit"],
    ],
  },
  mall: {
    headcount: [10, 15],
    order: "🛍️",
    hasEscalators: true,
    visits: [
      ["browse", "tryHat", "order", "balloon"],
      ["tryHat", "browse", "order", "parcels"],
      ["buyLunch", "lunch", "browse"],
      ["chat", "buyLunch", "lunch"],
    ],
  },
  theater: {
    headcount: [13, 19],
    pace: "stroll",
    program: "play",
    visits: [["watch"], ["chat", "watch"], ["lights", "watch"]],
  },
  igloo: {
    headcount: [6, 9],
    pace: "stroll",
    isHigh: true,
    // Long ones, so that its door isn't always open.
    visits: [
      ["television", "dance", "fridge", "eat", "drum"],
      ["dance", "game", "television", "nap"],
      ["fry", "eat", "dance", "television"],
      ["game", "dance", "television", "read"],
      ["play", "dance", "game", "television"],
      ["dance", "pet", "read", "television"],
    ],
  },
  school: {
    headcount: [8, 14],
    order: "🍕",
    hasLessons: "class",
    visits: [
      ["study", "order", "eat"],
      ["study", "announce"],
      ["chat", "study"],
      ["study", "order", "eat", "announce"],
    ],
  },
  dojo: {
    headcount: [6, 10],
    pace: "stroll",
    visits: [
      ["honor", "duel", "sit"],
      ["duel", "honor", "chat"],
      ["duel", "sit", "honor"],
    ],
  },
  lighthouse: {
    headcount: [11, 17],
    hasConcerts: true,
    doors: [{ to: "beacon", label: "Climb to the beacon" }],
    visits: [
      ["watch"],
      ["chat", "watch"],
      ["lookout", "watch"],
      ["watch", "dance"],
      ["play", "watch"],
      ["drum"],
      ["sing"],
      ["guitar"], // there are two of them
      ["guitar"],
      ["tuba"],
      ["maracas"],
    ],
  },
  beacon: {
    headcount: [4, 8],
    doors: [{ to: "lighthouse", label: "Go back down" }],
    outdoors: { side: 5.5, front: 3.5, sky: 0x004b90 },
    visits: [
      ["fly", "lookout"],
      ["stargaze", "browse"],
      ["lookout", "fly"],
      ["chat", "lookout"],
      ["switch", "lookout"],
      ["browse", "stargaze"],
      ["chat", "browse"],
    ],
  },
  bookRoom: {
    headcount: [8, 12],
    pace: "stroll",
    doors: [{ to: "coffeeShop", label: "Go downstairs" }],
    visits: [
      ["paper", "read"],
      ["browse", "paper", "read"],
      ["study", "listen"],
      ["game", "paper", "read"],
      ["game", "browse", "read"],
      ["chat", "paper", "read"],
    ],
  },
  attic: {
    headcount: [5, 9],
    pace: "stroll",
    hasFourInARow: true,
    doors: [{ to: "skiLodge", label: "Go back down" }],
    visits: [
      ["browse", "game"],
      ["read", "chat"],
      ["treasureMap", "browse"],
      ["rockingHorse", "read"],
      ["game", "rockingHorse"],
    ],
  },
  commandRoom: {
    headcount: [6, 11],
    pace: "run",
    doors: [{ to: "phoneOffice", label: "Back to the phones" }],
    hasLessons: "briefing",
    visits: [
      ["tinker", "study", "gadget"],
      ["study", "chat", "experiment"],
      ["study", "work"],
      ["experiment", "tinker"],
    ],
  },
  danceLounge: {
    headcount: [8, 14],
    doors: [{ to: "nightClub", label: "Go downstairs" }],
    hasMatches: true,
    visits: [
      ["arcade", "lookDown"],
      ["throw", "chat", "arcade"],
      ["lookDown", "drink", "throw"],
      ["can", "arcade"],
    ],
  },
  boilerRoom: {
    headcount: [4, 8],
    doors: [
      { to: "nightClub", label: "Climb back up" },
      { to: "undergroundPool", label: "To the pool" },
    ],
    visits: [
      ["rummage", "oldNews"],
      ["rummage", "oldNews"],
      ["chat", "rummage", "oldNews"],
      ["stoke", "chat"],
      ["gauge", "mop"],
      ["chat", "mop"],
    ],
  },
  spa: {
    headcount: [6, 12],
    pace: "stroll",
    doors: [{ to: "hotel", label: "Back to the lobby" }],
    visits: [
      ["sprint", "sit"],
      ["exercise", "sprint", "sleep"],
      ["press", "sprint", "exercise"],
      ["sprint", "press"],
      ["chat", "exercise", "sleep"],
      ["salon", "sleep"],
      ["train", "exercise", "shower"],
      ["shower", "sit"],
    ],
  },
  rooftop: {
    headcount: [9, 16],
    order: "🥤",
    doors: [{ to: "hotel", label: "Back to the lobby" }],
    outdoors: { side: 5, front: 3.5, sky: 0x004b90 },
    visits: [
      ["swim", "sleep"],
      ["order", "drink", "dance"],
      ["chat", "swim", "sit"],
      ["lookout", "dance", "order", "drink"],
      ["play", "order", "drink"],
      ["dance", "lookout", "swim"],
    ],
  },
  undergroundPool: {
    headcount: [4, 9],
    doors: [
      { to: "mineShack", label: "To the mine" },
      { to: "boilerRoom", label: "To the boiler room" },
    ],
    visits: [
      ["lengths", "browse"],
      ["chat", "lengths"],
      ["browse", "lengths"],
      ["lengths", "chat"],
    ],
  },
  caveMine: {
    headcount: [7, 11],
    pace: "stroll",
    side: 5.2, // without the tunnel of the cart
    doors: [{ to: "mineShack", label: "Up to the Mine Shack" }],
    // Everybody wears a helmet from the trough while it digs, and puts it back in the end.
    visits: [
      ["helmet", "shovel", "stash", "drink", "helmet"],
      ["browse", "helmet", "hammer", "drink", "helmet"],
      ["helmet", "hammer", "stash", "chat", "helmet", "bask"],
      ["helmet", "winch", "shovel", "chat", "helmet"],
      ["bask", "helmet", "shovel", "winch", "helmet"],
      ["browse", "bask", "drink"],
    ],
  },
  ship: {
    headcount: [8, 12],
    pace: "stroll",
    outdoors: { side: 5.95, front: 4.4, sky: 0x004f92 },
    visits: [
      ["mop", "chat", "sit"],
      ["browse", "treasureMap", "treasure"],
      ["treasureMap", "lookout", "chat"],
      ["lookout", "mop", "treasureMap"],
      ["chat", "treasure", "sit", "lookout"],
      ["browse", "sit", "chat"],
      ["crowsNest", "treasureMap", "lookout"], // the last, so that at first only whoever is up there wears a bandana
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
  caveMine: "Cave Mine",
}

/** What else on the island leads into a room. As in the original, the pool under the Plaza is reached by its manhole. */
const WAYS_DOWN: Partial<Record<ThingType, RoomName>> = { manhole: "undergroundPool" }

/** The room that something on the island leads to, if it does. */
export const roomBehind = (type: ThingType): RoomName | undefined =>
  catalogEntry(type).kind === "building" ? type : WAYS_DOWN[type]

/** Whether a room is the one behind a building's front door, rather than reached from inside another. */
export const hasFrontDoor = (room: RoomName) => !(room in HIDDEN_ROOM_TITLES)

export function roomTitle(room: RoomName): string {
  return room in HIDDEN_ROOM_TITLES ? HIDDEN_ROOM_TITLES[room as HiddenRoom] : catalogEntry(room as ThingType).name
}
