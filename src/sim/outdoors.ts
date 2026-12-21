import { catalogEntry, type ObjectType } from "./catalog"
import { footprint, SEA_LEVEL } from "./grid"
import type { Pose } from "./pose"
import type { PlacedObject } from "./state"

/** What a penguin has with it out at a place: a tube to slide on, a board under its feet, or a pet to play with. */
export type Gear = "tube" | "skateboard" | "surfboard" | "pet"

/** Where a penguin goes next at a place, and what it does once there. In tiles on the island, with the height. */
export interface Step {
  x: number
  y: number
  z: number
  /** How it moves there, when not walking, and how many tiles a second. */
  gait?: Pose | undefined
  speed?: number | undefined
  gear?: Gear | undefined
  /** The way the surface faces there, one tile long; left out when straight up. Riders stand square to it. */
  normal?: Direction | undefined
  stay?: Stay | undefined
}

export interface Direction {
  x: number
  y: number
  z: number
}

interface Stay {
  pose: Pose
  seconds: number
  heading: number
  /** How far away what it throws a snowball at is. */
  aim?: number | undefined
}

/** One thing to do at an outdoor place, for one penguin at a time. */
export interface Hangout {
  /** The same as long as the place and its way in stay where they are. */
  key: string
  /** The tile it is entered from, or none for a place that can't be walked to, which penguins never leave. */
  door?: { x: number; z: number } | undefined
  /** From the door back to it, ending on it. Without a door, they go round and round. */
  steps: Step[]
  /** Whether a penguin walking its pet may come too. */
  pets: boolean
}

// Plans are written as in each place's Blender script, blender/models/<name>.py: x to the right, y toward the
// back, and the height. So a point can be checked against the model.
type Point = readonly [x: number, y: number, up?: number]
type Plan = Omit<Step, "x" | "y" | "z" | "normal" | "stay"> & {
  at: Point
  normal?: Point
  stay?: Omit<Stay, "heading"> & { look: Point }
}

interface Visit {
  /** How to get there from the middle of the place, and back again unless `back` says otherwise. */
  way?: Plan[]
  doing: Plan[]
  back?: Plan[]
  pets?: true
}

interface PlacePlan {
  /**
   * The tiles just outside it that penguins come in from, best first, each with the way from there to `hub`.
   * None for a place that can't be walked to: penguins are already there.
   */
  ways: { door: Point; via: Point[] }[]
  /** An open spot in the middle that every visit starts from. */
  hub: Point
  visits: Visit[]
}

const walk = (...at: Point): Plan => ({ at })

/** Stays to do something, facing a point. A snowball is thrown at that point. */
function stayAt(at: Point, pose: Pose, seconds: number, look: Point): Plan {
  const aim = pose === "throw" ? Math.hypot(look[0] - at[0], look[1] - at[1]) : undefined
  return { at, stay: { pose, seconds, look, aim } }
}

/** Moves along points in a way other than walking. */
const glide = (points: Point[], gait: Pose, speed: number, gear?: Gear): Plan[] =>
  points.map((at) => ({ at, gait, speed, gear }))

/** A point on a surface, and which way the surface faces there. */
interface Spot {
  at: Point
  normal: Point
}

/** On a board along points of a surface, faster the lower down. */
function skateAlong(spots: Spot[]): Plan[] {
  const top = Math.max(...spots.map(({ at }) => at[2] ?? 0))
  return spots.map(({ at, normal }) => ({
    at,
    normal,
    gait: "board",
    speed: 0.7 + 4 * Math.sqrt(top - (at[2] ?? 0)),
    gear: "skateboard",
  }))
}

/**
 * From the middle of the half-pipe of the Skate Park, `y` from its front, rolling out to the corner of its surface `out`
 * from the middle on the left; then back and forth between that and the same on the right, and back down to the middle.
 */
const halfPipe = (y: number, out: number, passes: number) =>
  skateAlong([...corners(y, -1, -out), ...passesFromLeft(y, out, passes)])

/** Back and forth across the half-pipe from the corner `out` on the left, ending back down in the middle. */
function passesFromLeft(y: number, out: number, passes: number): Spot[] {
  const spots: Spot[] = []
  for (let pass = 0; pass < passes; pass++)
    spots.push(...corners(y, pass % 2 ? out : -out, pass % 2 ? -out : out).slice(1))
  return [...spots, ...corners(y, passes % 2 ? out : -out, 0).slice(1)]
}

/** The corners of the half-pipe's surface from one to another, both included, as `pipe` numbers them. */
function corners(y: number, from: number, to: number): Spot[] {
  const step = Math.sign(to - from)
  return Array.from({ length: Math.abs(to - from) + 1 }, (_, k) => pipe(from + k * step, y))
}

/**
 * A corner of the surface of the half-pipe as `_pipe` in blender/models/skatePark.py makes it, `y` from its front:
 * 0 in the middle, up to 8 at the top on the right, and down to -8 on the left. 8 is half its STEPS there.
 */
function pipe(corner: number, y: number): Spot {
  const t = corner / 8
  const side = Math.max(0, Math.abs(t) - 0.34) / 0.66
  const a = (side * Math.PI) / 2
  const x = side ? Math.sign(t) * (0.36 + 0.84 * Math.sin(a)) : (t / 0.34) * 0.36
  const [right, up] = [-Math.sign(t) * 0.82 * Math.sin(a), 0.84 * Math.cos(a)]
  const length = Math.hypot(right, up)
  return { at: [x, y, 0.82 * (1 - Math.cos(a)) + 0.04], normal: [right / length, 0, up / length] }
}

/** Laps of an oval on the ice of the Ice Rink. */
function laps(wide: number, deep: number, count: number, clockwise: boolean): Plan[] {
  const POINTS = 12
  const points: Point[] = []
  for (let k = 1; k <= POINTS * count; k++) {
    const angle = -Math.PI / 2 + ((clockwise ? -1 : 1) * Math.PI * 2 * k) / POINTS
    points.push([wide * Math.cos(angle), deep * Math.sin(angle), RINK])
  }
  return glide(points, "skate", 1.8)
}

const RINK = 0.104
/** The top of the Iceberg, TOP in blender/models/iceberg.py. */
const ICEBERG = SEA_LEVEL + 0.5

/**
 * A point on Sled Mountain as `ground` in blender/models/sledMountain.py makes it where its runs are, which has no bumps:
 * an angle and 0 to 1 up.
 */
function hill(degrees: number, up: number): Vector {
  const around = (degrees * Math.PI) / 180
  const front = Math.max(0, -Math.sin(around)) ** 2
  const reach = 0.8 + 1.5 * (1 - up) ** (1.5 - 0.35 * front)
  return [reach * Math.cos(around), reach * Math.sin(around) + 0.62 * up, 2.6 * up]
}

/**
 * How many rings Sled Mountain's slopes are made of, from the bottom to the top: `levels` in hill() in
 * blender/models/sledMountain.py, in the light model the game shows.
 */
const HILL_RINGS = 7
/**
 * The top of the snow on Sled Mountain's summit, as the model has it: hill() lays it at HEIGHT - 0.03 over the top ring
 * of the slopes, which is at HEIGHT, 2.6.
 */
const SUMMIT = 2.66

/** A point on Sled Mountain, as for `hill`, and which way its slope faces there. */
function onHill(degrees: number, up: number): Spot {
  const NEAR = 1e-3
  const [downX, downY, downUp] = towards(hill(degrees, Math.min(1, up + NEAR)), hill(degrees, Math.max(0, up - NEAR)))
  const [acrossX, acrossY, acrossUp] = towards(hill(degrees - NEAR, up), hill(degrees + NEAR, up))
  const normal = [
    downY * acrossUp - downUp * acrossY,
    downUp * acrossX - downX * acrossUp,
    downX * acrossY - downY * acrossX,
  ] as const
  const length = Math.hypot(...normal)
  return { at: hill(degrees, up), normal: [normal[0] / length, normal[1] / length, normal[2] / length] }
}

/** The way from one point to another. */
const towards = ([x, y, up]: Vector, [toX, toY, toUp]: Vector): Vector => [toX - x, toY - y, toUp - up]

type Vector = readonly [x: number, y: number, up: number]

/**
 * Round the bottom wheel of the chairlift and up it, under the cable going up, low enough for the cable sloping down
 * behind to stay above the head. The cable's ends are those `lift_cables` in blender/models/sledMountain.py works out.
 */
function chairlift(): Plan[] {
  const [low, high] = [
    [2.25, -1.636, 0.785],
    [0.76, 0.974, 3.805],
  ] as const
  // A share of the way up the cable, and how far below it the penguin sits.
  const below = (t: number, drop: number): Point => [
    low[0] + (high[0] - low[0]) * t,
    low[1] + (high[1] - low[1]) * t,
    low[2] + (high[2] - low[2]) * t - drop,
  ]
  return [
    walk(2.3, -2.05),
    walk(2.35, -1.75),
    walk(2.1, -1.3),
    ...glide([below(0.12, 0.64), below(0.5, 0.7), below(0.92, 0.75)], "sit", 0.9),
  ]
}

/** A point on the snow round the foot of Sled Mountain, clear of its slope: an angle, as for `hill`. */
function aroundFoot(degrees: number): Point {
  const around = (degrees * Math.PI) / 180
  return [2.45 * Math.cos(around), 2.45 * Math.sin(around)]
}

/** Halfway between straight up and the way a slope faces, for where level snow tips over onto it. */
function halfUp([x, y, up = 0]: Point): Vector {
  const length = Math.hypot(x, y, up + 1)
  return [x / length, y / length, (up + 1) / length]
}

/**
 * Twice up the lift, along the top and down one of the runs on a tube, at `degrees` round the hill, then round its foot
 * back to the lift. The runs are followed ring by ring, as the model is made, so the tube keeps to the snow.
 */
function sledRuns(degrees: number): Visit {
  const rings = Array.from({ length: HILL_RINGS }, (_, k) => onHill(degrees, (HILL_RINGS - 1 - k) / HILL_RINGS))
  const [first] = rings as [Spot]
  // Leaning halfway where level snow tips over onto the slope at the top and where the slope meets it at the bottom,
  // going over the top ring just under the summit's snow, and a little above the corner at the bottom, which a round
  // tube can't reach into.
  const [x, y] = hill(degrees, 1)
  const lip: Spot = { at: [x, y, SUMMIT - 0.04], normal: halfUp(first.normal) }
  const bottom = rings.pop()!
  const [bottomX, bottomY, bottomUp = 0] = bottom.at
  const [rightAbove, backAbove, upAbove] = halfUp(bottom.normal)
  const ABOVE = 0.02
  const foot: Spot = {
    at: [bottomX + rightAbove * ABOVE, bottomY + backAbove * ABOVE, bottomUp + upAbove * ABOVE],
    normal: [rightAbove, backAbove, upAbove],
  }
  const start: Point = [x * 0.84, y + 0.16 * (0.62 - y), SUMMIT] // a little in from the edge, toward the middle
  const back: Plan[] = []
  for (let at = degrees + 15; at <= -60; at += 15) back.push(walk(...aroundFoot(at)))
  const ride = [
    ...chairlift(),
    walk(0.6, 0.4, SUMMIT),
    walk(0.45, 0.1, SUMMIT), // in front of the runs' signs
    { ...stayAt(start, "sit", 1.5, [x * 1.2, -2]), gear: "tube" as const },
    ...[lip, ...rings, foot].map(({ at, normal }): Plan => ({ at, normal, gait: "sit", speed: 3.2, gear: "tube" })),
    ...glide([aroundFoot(degrees)], "sit", 1.4, "tube"), // slowing down on level snow at the bottom
    ...back,
    walk(1.6, -2.4),
  ]
  return { doing: [...ride, ...ride], back: [] }
}

/** From the front of the Snow Forts round the right of the red fort's wall and turret, and of the snowman. */
const AROUND_RED_FORT = [walk(0.85, -1.82), walk(1.57, -1.82), walk(1.57, -0.62)]

/** On from there, between the forts and round the left of the blue fort's turret, to behind its wall. */
const BEHIND_BLUE_FORT = [
  walk(0.3, -0.5),
  walk(-0.82, 0.3),
  walk(-0.83, 0.55),
  walk(-0.72, 0.77),
  walk(-0.55, 0.87),
  walk(-0.35, 0.89),
  walk(-0.2, 0.84),
]

/**
 * Heights from blender/models/cove.py, to keep in step with it: beach the island's snow, just over the cove's own
 * ground (SHORE_TOP in blender/lib.py), path BOARDWALK on the staircase at the back, log the top of a log, deck the
 * boards of the round deck (DECK_FLOOR + 0.008), chair the seats of its chairs.
 */
const COVE = { beach: 0, path: 0.045, log: 0.17, deck: 0.053, chair: 0.19 }

/** From the Cove's middle up past the towels and behind the logs round the fire, to the foot of its staircase. */
const UP_THE_BEACH: Point[] = [
  [0.2, 0.3, COVE.beach],
  [0.05, 0.55, COVE.beach],
  [-0.25, 0.7, COVE.beach],
  [-0.55, 0.85, COVE.beach],
]
const UP_THE_COVE = UP_THE_BEACH.map((at) => walk(...at))

/** From the Cove's middle round behind its round deck, past the hut's steps. */
const BEHIND_THE_DECK = [walk(0.3, 0.5, COVE.beach), walk(0.65, 0.85, COVE.beach)]

/**
 * Heights from blender/models/dock.py, to keep in step with it: snow the island's, just over the dock's own ground
 * (GROUND), pier DECK, boatFloor BOAT_Z + GUNWALE, boatSeat that + CUSHION, picnicSeat TABLE_SEAT, bench the bench
 * model's 0.235 seat at the Dock's 0.72 scale.
 */
const DOCK = { snow: 0, pier: 0.06, boatFloor: -0.17, boatSeat: -0.13, picnicSeat: 0.235, bench: 0.17 }

/** From the Dock's middle onto the shore end of its pier. */
const UP_ONTO_PIER = [walk(-0.64, 0.1, DOCK.snow), walk(-0.64, -0.2, DOCK.pier)]

/** Then out along the planks over the sea. */
const ONTO_PIER = [...UP_ONTO_PIER, walk(-0.64, -1.3, DOCK.pier)]

/** Along the pier and down off its edge into the speedboat beside it, in front of its two front seats. */
const INTO_BOAT = [
  ...ONTO_PIER,
  walk(-0.95, -1.4, DOCK.pier),
  walk(-1.22, -1.4, DOCK.pier),
  walk(-1.57, -1.4, DOCK.boatFloor),
]

/** What penguins do at each outdoor spot, following the rooms of the original game. */
const PLANS: Partial<Record<ObjectType, PlacePlan>> = {
  // A snowball fight between the red fort in front and the blue one behind, and someone aiming at the clock's target.
  snowForts: {
    ways: [{ door: [0, -2.5], via: [] }],
    hub: [0.3, -1.55],
    visits: [
      {
        way: [walk(0, -1.25, 0.09), walk(-0.1, -1.12, 0.09)],
        doing: [stayAt([-0.6, -1.13, 0.09], "throw", 25, [-0.04, 0.68])],
      },
      { way: [walk(0.05, -1.2, 0.09)], doing: [stayAt([-0.12, -1.13, 0.09], "throw", 25, [0.68, 0.6])] },
      {
        way: [...AROUND_RED_FORT, ...BEHIND_BLUE_FORT],
        doing: [stayAt([-0.04, 0.68], "throw", 25, [-0.6, -1.13])],
      },
      {
        way: [...AROUND_RED_FORT, ...BEHIND_BLUE_FORT, walk(0.1, 0.8)],
        doing: [stayAt([0.68, 0.6], "throw", 25, [-0.12, -1.13])],
      },
      { way: AROUND_RED_FORT, doing: [stayAt([1.05, -0.35], "throw", 20, [1.24, 1.08])] },
    ],
  },
  // Skateboarding in the half-pipe, and resting on the deck above it.
  skatePark: {
    ways: [
      { door: [0.5, -2.5], via: [] },
      { door: [1.5, -2.5], via: [[0.6, -1.9, 0.04]] },
    ],
    hub: [0.47, -1.15, 0.04],
    visits: [
      { way: [walk(0.3, -0.5, 0.04), walk(0, 0.1, 0.04)], doing: halfPipe(0.1, 6, 16), back: [walk(0.3, -0.5, 0.04)] },
      { way: [walk(0.3, -0.5, 0.04), walk(0, 1.0, 0.04)], doing: halfPipe(1.0, 5, 16), back: [walk(0.3, -0.5, 0.04)] },
      {
        way: stairs(),
        doing: [
          stayAt([1.3, 0.55, 0.89], "stand", 2, [0, 0.55]),
          // Dropping in over the edge of the deck and across, then back and forth as from the middle.
          ...skateAlong([{ at: [1.19, 0.55, 0.89], normal: [0, 0, 1] }, ...corners(0.55, 7, -6)]),
          ...skateAlong(passesFromLeft(0.55, 6, 12)),
        ],
        back: [walk(0, 0.1, 0.04), walk(0.3, -0.5, 0.04)],
      },
      { way: stairs(), doing: [stayAt([1.71, 1.015, 1.04], "sit", 16, [1.71, 0])] },
      {
        way: stairs(),
        doing: [stayAt([1.32, 0.2, 0.89], "stand", 5, [0, 0.4]), stayAt([1.32, 0.2, 0.89], "wave", 2, [0, 0.4])],
      },
    ],
  },
  // Sitting around the campfire, lying in the sun, surfing, and a drink on the deck.
  cove: {
    ways: [{ door: [-1, 2.5], via: [[-1.1, 1.9, COVE.path], [-1.1, 0.95, COVE.path], ...UP_THE_BEACH.toReversed()] }],
    hub: [-0.25, -0.15, COVE.beach],
    visits: [
      {
        way: [
          ...UP_THE_COVE,
          walk(-1.1, 0.92, COVE.beach),
          walk(-1.3, 0.82, COVE.beach),
          walk(-1.41, 0.46, COVE.beach),
        ],
        doing: [stayAt([-1.21, 0.29, COVE.log], "sit", 30, [-0.75, 0.05])],
      },
      {
        way: [...UP_THE_COVE.slice(0, 2), walk(-0.25, 0.69, COVE.beach)],
        doing: [stayAt([-0.39, 0.47, COVE.log], "sit", 30, [-0.75, 0.05])],
      },
      {
        way: [walk(-0.45, -0.6, COVE.beach), walk(-0.69, -0.61, COVE.beach)],
        doing: [stayAt([-0.75, -0.37, COVE.log], "sit", 30, [-0.75, 0.05])],
      },
      { doing: [stayAt([0.0, -0.1, COVE.beach], "doze", 30, [0.0, -0.7])] },
      { doing: [stayAt([0.36, -0.12, COVE.beach], "sit", 25, [0.36, -0.7])] },
      {
        // Down the beach on a board and out over the waves, in and out again, then in on a wave and up the beach.
        way: [walk(0.3, -0.45, COVE.beach)],
        doing: [
          stayAt([0.4, -0.68, COVE.beach], "stand", 1, [1, -1.3]),
          ...glide(
            [
              [0.62, -1.05, -0.03],
              [0.85, -1.3, -0.2],
              [1.3, -1.55, SEA_LEVEL],
            ],
            "board",
            1,
            "surfboard",
          ),
          ...glide([[0.55, -1.55, SEA_LEVEL]], "board", 1.6, "surfboard"),
          ...glide([[1.5, -1.5, SEA_LEVEL]], "board", 0.6, "surfboard"),
          ...glide([[0.45, -1.5, SEA_LEVEL]], "board", 1.6, "surfboard"),
          ...glide(
            [
              [0.5, -1.3, -0.2],
              [0.45, -1.05, -0.03],
              [0.4, -0.68, COVE.beach],
            ],
            "board",
            1,
            "surfboard",
          ),
        ],
      },
      {
        way: [...BEHIND_THE_DECK, walk(0.7, 0.5, COVE.deck)],
        doing: [stayAt([0.7, 0.25, COVE.chair], "sit", 30, [1.3, 0.25])],
      },
      {
        way: [...BEHIND_THE_DECK, walk(1.3, 0.9, COVE.beach), walk(1.3, 0.5, COVE.deck)],
        doing: [stayAt([1.3, 0.25, COVE.chair], "sit", 30, [0.7, 0.25])],
      },
      {
        // By the surfboards, looking out to sea.
        way: [...BEHIND_THE_DECK],
        doing: [stayAt([1.05, 1.05, COVE.beach], "stand", 12, [1.05, -1.5])],
      },
    ],
  },
  // Sitting on the end of the pier and in the speedboat, looking out over the water, and resting on the shore.
  dock: {
    ways: [
      {
        door: [0.5, 2.5],
        via: [
          [0.55, 1.6, DOCK.snow],
          [0.6, 0.9, DOCK.snow],
        ],
      },
      {
        door: [2.5, 1.5],
        via: [
          [1.6, 1.4, DOCK.snow],
          [0.6, 1.45, DOCK.snow],
          [0.6, 0.9, DOCK.snow],
        ],
      },
    ],
    hub: [0.35, 0.3, DOCK.snow],
    visits: [
      { way: ONTO_PIER, doing: [stayAt([-0.75, -1.85, DOCK.pier], "sit", 30, [-0.75, -3])] },
      {
        way: UP_ONTO_PIER,
        doing: [
          stayAt([-0.6, -0.75, DOCK.pier], "stand", 8, [1, -0.75]),
          stayAt([-0.6, -0.75, DOCK.pier], "wave", 2, [1, -0.75]),
        ],
      },
      {
        way: [...ONTO_PIER, walk(-0.52, -1.45, DOCK.pier)],
        doing: [stayAt([-0.42, -1.45, DOCK.pier], "sit", 30, [1, -1.45])],
      },
      // The driver steps back onto the cushion. The stern's cushions have no way in that clears the seats' backs.
      { way: INTO_BOAT, doing: [stayAt([-1.57, -1.42, DOCK.boatSeat], "sit", 30, [-1.57, 1])] },
      { way: [walk(1.05, 0.25, DOCK.snow)], doing: [stayAt([1.05, 0.49, DOCK.picnicSeat], "sit", 30, [1.05, 1])] },
      {
        way: [walk(0.6, 0.55, DOCK.snow), walk(0.6, 1.38, DOCK.snow), walk(1.4, 1.38, DOCK.snow)],
        doing: [stayAt([1.4, 1.15, DOCK.picnicSeat], "sit", 30, [1.4, 0])],
      },
      {
        way: [walk(-0.2, 1.15, DOCK.snow), walk(-1.1, 1.15, DOCK.snow)],
        doing: [stayAt([-1.36, 1.12, DOCK.bench], "sit", 30, [0, 1.12])],
      },
      {
        way: [walk(0.1, 0.0, DOCK.snow)],
        doing: [
          stayAt([0.1, -0.42, DOCK.snow], "stand", 6, [0.1, -1.5]),
          stayAt([0.1, -0.42, DOCK.snow], "wave", 2, [0.1, -1.5]),
        ],
      },
    ],
  },
  // Playing with pets, riding the ropes over the pool, and waving from the boardwalk.
  petPark: {
    ways: [
      {
        door: [-0.5, -2.5],
        via: [
          [-0.2, -1.8],
          [-0.15, -1.45],
        ],
      },
      {
        door: [2.5, -1.5],
        via: [
          [1.75, -1.65],
          [1.2, -1.6],
          [0.75, -1.4],
        ],
      },
    ],
    hub: [0.2, -1.3],
    visits: [
      { doing: [{ ...stayAt([-0.75, -1.25], "pet", 14, [-0.75, -0.9]), gear: "pet" }], pets: true },
      { doing: [{ ...stayAt([0.6, -1.38], "pet", 14, [0.7, -1.08]), gear: "pet" }], pets: true },
      {
        // Straight up the stone steps, onto the platform behind the seat and forward onto it, then along under the
        // rope, letting go over the sand. The seat and the rope are SEAT and the first of ROPES in
        // blender/models/petPark.py: the rope runs from -0.74, 0.36 at the top to the post at 0.12, -0.79.
        way: [walk(-1.05, -0.55), walk(-1.05, 0.12, 0.28), walk(-0.7, 0.306, 0.38)],
        doing: [
          stayAt([-0.568, 0.13, 0.53], "sit", 1.5, [0.12, -0.79]),
          ...glide(
            [
              [-0.31, -0.215, 0.42],
              [-0.052, -0.56, 0.3],
            ],
            "sit",
            1.6,
          ),
          walk(0.17, -0.97, 0.088),
        ],
        back: [],
      },
      {
        // Over the boulder at the end of the boardwalk, and along it to wave beside the hollow trunk.
        way: [
          walk(0.75, -1.4),
          walk(1.0, -1.25),
          walk(1.05, -0.9),
          walk(1.22, -0.52, 0.23),
          walk(1.2, -0.22, 0.24),
          walk(0.9, 0.12, 0.3),
        ],
        doing: [
          stayAt([0.62, 0.38, 0.37], "stand", 4, [0.1, -0.5]),
          stayAt([0.62, 0.38, 0.37], "wave", 2, [0.1, -0.5]),
        ],
      },
    ],
  },
  // In through the open gate at the front, skating round and round, and watching from the side.
  iceRink: {
    ways: [{ door: [0, -2], via: [] }],
    hub: [0, -1.36, 0.05],
    visits: [
      { way: [walk(0, -0.8, RINK)], doing: laps(0.85, 0.62, 8, false) },
      { way: [walk(0, -0.8, RINK)], doing: laps(0.6, 0.42, 8, true) },
      { way: [walk(0, -0.8, RINK)], doing: laps(0.36, 0.24, 10, false) },
      {
        way: [walk(-0.7, -1.38, 0.05)],
        doing: [stayAt([-0.7, -1.38, 0.05], "stand", 8, [-0.7, 0]), stayAt([-0.7, -1.38, 0.05], "wave", 2, [-0.7, 0])],
      },
    ],
  },
  // Up the chairlift and down a run on a tube, as in the sled race.
  sledMountain: {
    ways: [{ door: [2, -3], via: [] }],
    hub: [1.9, -2.2],
    visits: [sledRuns(-90), sledRuns(-120), sledRuns(-60)],
  },
  // Out in the sea, so the penguins there stay and dance, as everyone did to try to tip the iceberg over.
  iceberg: {
    ways: [],
    hub: [0, 0],
    visits: [
      {
        doing: [
          stayAt([-1.2, -0.45, ICEBERG], "dance", 24, [-1.2, -2]),
          stayAt([-1.2, -0.45, ICEBERG], "wave", 2, [-1.2, -2]),
          stayAt([-0.8, 0.05, ICEBERG], "stand", 4, [0, -2]),
        ],
      },
      {
        doing: [
          stayAt([-0.4, -0.65, ICEBERG], "dance", 16, [-0.4, -2]),
          stayAt([-0.4, -0.65, ICEBERG], "sit", 10, [-0.4, -2]),
          stayAt([-0.4, -0.65, ICEBERG], "stand", 3, [-0.4, -2]),
        ],
      },
      {
        doing: [
          stayAt([0.4, -0.4, ICEBERG], "wave", 2, [0.4, -2]),
          stayAt([0.4, -0.4, ICEBERG], "dance", 24, [0.4, -2]),
          stayAt([0.75, 0, ICEBERG], "stand", 5, [0, -2]),
        ],
      },
    ],
  },
}

/**
 * From the front of the Skate Park up both flights of stairs to the deck at the right of the half-pipe, keeping to the
 * left of each flight's handrail.
 */
function stairs(): Plan[] {
  return [
    walk(0.6, -1.9, 0.04),
    walk(1.05, -1.92, 0.04),
    walk(1.05, -1.3, 0.44),
    walk(1.12, -1.04, 0.44),
    walk(1.25, -1.02, 0.44),
    walk(1.37, -0.36, 0.89),
    walk(1.4, -0.1, 0.89),
  ]
}

/**
 * Everything there is to do at the outdoor places that stand on the island. A place is entered from the first of its
 * doors that `isOpen`, and left out when none is.
 */
export function hangoutsAt(objects: Iterable<PlacedObject>, isOpen: (x: number, z: number) => boolean): Hangout[] {
  const hangouts: Hangout[] = []
  for (const object of objects) {
    const plan = PLANS[object.type]
    if (!plan) continue
    const toIsland = islandPoints(object)
    const ways = plan.ways.map((way) => ({ ...way, tile: tileAt(toIsland(way.door)) }))
    const way = ways.find(({ tile }) => isOpen(tile.x, tile.z))
    if (ways.length > 0 && !way) continue
    const door = way?.tile
    const { width, depth } = catalogEntry(object.type)
    const edge: Point | undefined = way && [clamp(way.door[0], width / 2), clamp(way.door[1], depth / 2)]
    const toHub = way ? [edge!, ...way.via, plan.hub].map((at) => walk(...at)) : []
    for (const [
      i,
      { way: there = [], doing, back = there.map(({ at }) => walk(...at)).toReversed(), pets },
    ] of plan.visits.entries()) {
      const plans = way ? [...toHub, ...there, ...doing, ...back, ...toHub.toReversed()] : doing
      const steps = plans.map((each) => toStep(each, toIsland))
      if (door) steps.push({ ...door, y: 0 })
      const key = `${object.type}@${object.x},${object.z},${object.rotation}:${i}>${door ? `${door.x},${door.z}` : ""}`
      hangouts.push({ key, door, steps, pets: pets ?? false })
    }
  }
  return hangouts
}

/** The tile a point is on. */
const tileAt = ({ x, z }: { x: number; z: number }) => ({ x: Math.round(x), z: Math.round(z) })

const clamp = (value: number, half: number) => Math.min(half, Math.max(-half, value))

/** Turns points of a place's plan into tiles on the island, as the place is turned and placed. */
function islandPoints({ type, x, z, rotation }: PlacedObject) {
  const { width, depth } = footprint(type, rotation)
  const middleX = x + width / 2 - 0.5
  const middleZ = z + depth / 2 - 0.5
  const angle = (rotation * Math.PI) / 2
  const [cos, sin] = [Math.cos(angle), Math.sin(angle)]
  return ([right, back, up = 0]: Point) => {
    const front = -back
    return { x: middleX + right * cos + front * sin, y: up, z: middleZ - right * sin + front * cos }
  }
}

function toStep({ at, normal, stay, ...how }: Plan, toIsland: ReturnType<typeof islandPoints>): Step {
  const step: Step = { ...toIsland(at), ...how }
  if (normal) {
    const [from, to] = [toIsland([0, 0]), toIsland(normal)]
    step.normal = { x: to.x - from.x, y: to.y, z: to.z - from.z }
  }
  if (!stay) return step
  const look = toIsland(stay.look)
  const heading = Math.atan2(look.x - step.x, look.z - step.z)
  return { ...step, stay: { pose: stay.pose, seconds: stay.seconds, heading, aim: stay.aim } }
}
