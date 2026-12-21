import { catalogEntry, type ObjectType } from "./catalog"
import { footprint } from "./grid"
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
  stay?: Stay | undefined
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
type Plan = Omit<Step, "x" | "y" | "z" | "stay"> & { at: Point; stay?: Omit<Stay, "heading"> & { look: Point } }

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

/** Goes back and forth across the half-pipe of the Skate Park, faster low down. */
function halfPipe(y: number, reach: number, passes: number): Plan[] {
  const SIDES = 7
  const plans: Plan[] = []
  for (let pass = 0; pass < passes; pass++) {
    for (let k = 0; k <= SIDES; k++) {
      const x = reach * (pass % 2 === 0 ? -1 : 1) * Math.cos((Math.PI * k) / SIDES)
      const up = pipeHeight(x)
      plans.push(...glide([[x, y, up]], "board", 0.7 + 4 * Math.sqrt(pipeHeight(reach) - up), "skateboard"))
    }
  }
  return plans
}

/** The surface of the half-pipe, as `_pipe` in blender/models/skatePark.py makes it. */
function pipeHeight(x: number): number {
  const side = Math.max(0, Math.abs(x) - 0.36) / 0.84
  return 0.82 * (1 - Math.cos(Math.asin(Math.min(1, side)))) + 0.04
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

/** A point on Sled Mountain, as `ground` in blender/models/sledMountain.py, without its bumps: an angle and 0 to 1 up. */
function hill(degrees: number, up: number): Point {
  const around = (degrees * Math.PI) / 180
  const front = Math.max(0, -Math.sin(around)) ** 2
  const reach = 0.8 + 1.5 * (1 - up) ** (1.5 - 0.35 * front)
  return [reach * Math.cos(around), reach * Math.sin(around) + 0.62 * up, 2.6 * up]
}

/** Up the chairlift, along one of the cables, sitting a little below it. */
function chairlift(): Plan[] {
  const [low, high] = [
    [2.25, -1.64, 0.4],
    [0.76, 0.97, 3.14],
  ] as const
  const shares = [0.04, 0.3, 0.6, 0.88]
  const points = shares.map((t): Point => [
    low[0] + (high[0] - low[0]) * t,
    low[1] + (high[1] - low[1]) * t,
    low[2] + (high[2] - low[2]) * t,
  ])
  return [walk(2.25, -1.85), ...glide(points, "sit", 0.9)]
}

/** Twice up the lift, along the top and down one of the runs on a tube. */
function sledRuns(degrees: number): Visit {
  const down = [0.9, 0.75, 0.6, 0.45, 0.3, 0.15, 0].map((up) => hill(degrees, up))
  const [top] = down as [Point]
  const bottom = down.at(-1)!
  const ride = [
    ...chairlift(),
    walk(0.62, 0.55, 2.66),
    walk(top[0] * 0.6, 0.15, 2.66),
    { ...stayAt(top, "sit", 1.5, [top[0] * 1.2, -2]), gear: "tube" as const },
    ...glide(down.slice(1, -1), "sit", 3.2, "tube"),
    ...glide([bottom], "sit", 1.4, "tube"), // slowing down at the bottom
    walk(1.2, -2.45),
  ]
  return { doing: [...ride, ...ride], back: [] }
}

/** From the front of the Snow Forts round the right of the red fort's wall and turret, below the snowman. */
const AROUND_RED_FORT = [walk(0.85, -1.82), walk(1.38, -1.82), walk(1.38, -0.62)]

/**
 * Heights from blender/models/dock.py, to keep in step with it: snow GROUND, pier DECK, boatSide the cockpit rail
 * (GUNWALE + 0.025), boatFloor GUNWALE, boatSeat GUNWALE + CUSHION, picnicSeat TABLE_SEAT, bench the bench model's
 * 0.235 seat at the Dock's 0.72 scale.
 */
const DOCK = {
  snow: 0.03,
  pier: 0.15,
  boatSide: 0.235,
  boatFloor: 0.21,
  boatSeat: 0.25,
  picnicSeat: 0.235,
  bench: 0.17,
}

/** From behind the snow bank at the shore end of the Dock's pier, up over it onto the planks. */
const UP_ONTO_PIER = [walk(-0.2, 1.15, DOCK.snow), walk(-0.64, 1.15, DOCK.snow), walk(-0.64, 0.9, DOCK.pier)]

/** Then out along the planks. */
const ONTO_PIER = [...UP_ONTO_PIER, walk(-0.64, -0.5, DOCK.pier)]

/** Along the pier, onto the speedboat's side and down into it, in front of its two front seats. */
const INTO_BOAT = [
  ...ONTO_PIER,
  walk(-0.95, -0.61, DOCK.pier),
  walk(-1.24, -0.61, DOCK.boatSide),
  walk(-1.57, -0.61, DOCK.boatFloor),
]

/** What penguins do at each outdoor spot, following the rooms of the original game. */
const PLANS: Partial<Record<ObjectType, PlacePlan>> = {
  // A snowball fight between the red fort in front and the blue one behind, and someone aiming at the clock's target.
  snowForts: {
    ways: [{ door: [0, -2.5], via: [] }],
    hub: [0.3, -1.55],
    visits: [
      { way: [walk(0, -1.25, 0.09)], doing: [stayAt([-0.7, -1.05, 0.09], "throw", 25, [-0.04, 0.68])] },
      { way: [walk(0.05, -1.2, 0.09)], doing: [stayAt([-0.15, -1.08, 0.09], "throw", 25, [0.72, 0.55])] },
      {
        way: [...AROUND_RED_FORT, walk(0.3, -0.5), walk(-0.75, 0.1), walk(-0.8, 0.85)],
        doing: [stayAt([-0.04, 0.68], "throw", 25, [-0.7, -1.05])],
      },
      {
        way: [...AROUND_RED_FORT, walk(0.3, -0.5), walk(-0.75, 0.1), walk(-0.8, 0.95), walk(0.1, 0.95)],
        doing: [stayAt([0.72, 0.55], "throw", 25, [-0.15, -1.08])],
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
      { way: [walk(0.3, -0.5, 0.04), walk(0, 0.1, 0.04)], doing: halfPipe(0.1, 0.95, 16) },
      { way: [walk(0.3, -0.5, 0.04), walk(0, 1.0, 0.04)], doing: halfPipe(1.0, 0.85, 16) },
      {
        way: stairs(),
        doing: [stayAt([1.3, 0.55, 0.89], "stand", 2, [0, 0.55]), ...halfPipe(0.55, 1.05, 14).slice(8)],
        back: [walk(0, 0.1, 0.04), walk(0.3, -0.5, 0.04)],
      },
      { way: stairs(), doing: [stayAt([1.71, 1.07, 1.02], "sit", 16, [1.71, 0])] },
      {
        way: stairs(),
        doing: [stayAt([1.32, 0.2, 0.89], "stand", 5, [0, 0.4]), stayAt([1.32, 0.2, 0.89], "wave", 2, [0, 0.4])],
      },
    ],
  },
  // Sitting around the campfire, lying in the sun, surfing, and a drink on the deck.
  cove: {
    ways: [
      {
        door: [-2.5, 0],
        via: [
          [-1.65, 0.3, 0.03],
          [-1.1, 0.32, 0.03],
        ],
      },
      {
        door: [-0.5, 2],
        via: [
          [-0.98, 1.42, 0.72],
          [-0.98, 0.5, 0.03],
        ],
      },
    ],
    hub: [-0.55, 0.15, 0.03],
    visits: [
      { way: [walk(-1.2, 0.25, 0.03)], doing: [stayAt([-1.66, -0.21, 0.17], "sit", 30, [-1.2, -0.45])] },
      { doing: [stayAt([-0.84, -0.03, 0.17], "sit", 30, [-1.2, -0.45])] },
      {
        way: [walk(-0.55, -0.6, 0.03), walk(-0.95, -1.1, 0.03)],
        doing: [stayAt([-1.32, -0.95, 0.17], "sit", 30, [-1.2, -0.45])],
      },
      { doing: [stayAt([-0.35, -0.2, 0.03], "doze", 30, [-0.35, -1])] },
      { doing: [stayAt([0.08, -0.22, 0.03], "sit", 25, [0.08, -1])] },
      {
        way: [walk(0.25, -0.55, 0.03)],
        doing: [
          stayAt([0.3, -0.62, 0.04], "stand", 1, [1, -1.2]),
          ...glide([[1.3, -1.15, 0.04]], "board", 0.6, "surfboard"),
          ...glide([[0.45, -0.72, 0.04]], "board", 1.6, "surfboard"),
          ...glide([[1.5, -0.88, 0.04]], "board", 0.6, "surfboard"),
          ...glide([[0.4, -0.66, 0.04]], "board", 1.6, "surfboard"),
        ],
      },
      {
        way: [walk(0.5, 0.08, 0.06), walk(0.95, 0.1, 0.13)],
        doing: [stayAt([1.12, 0.1, 0.25], "sit", 30, [1.72, 0.1])],
      },
      {
        way: [walk(0.5, 0.08, 0.06), walk(0.95, 0.1, 0.13), walk(1.42, -0.28, 0.13)],
        doing: [stayAt([1.72, 0.1, 0.25], "sit", 30, [1.12, 0.1])],
      },
      { way: [walk(0.9, 0.42, 0.06)], doing: [stayAt([1.5, 0.55, 0.1], "stand", 8, [1.5, 1])] },
    ],
  },
  // Sitting on the end of the pier and in the speedboat, looking out over the water, and resting on the shore.
  dock: {
    ways: [
      { door: [2.5, 0], via: [[1.6, 0.12, DOCK.snow]] },
      { door: [0.5, 2], via: [[0.5, 1.0, DOCK.snow]] },
    ],
    hub: [0.35, 0.3, DOCK.snow],
    visits: [
      { way: ONTO_PIER, doing: [stayAt([-0.75, -1.12, DOCK.pier], "sit", 30, [-0.75, -2])] },
      {
        way: UP_ONTO_PIER,
        doing: [
          stayAt([-0.6, 0.1, DOCK.pier], "stand", 8, [1, 0.1]),
          stayAt([-0.6, 0.1, DOCK.pier], "wave", 2, [1, 0.1]),
        ],
      },
      {
        way: [...ONTO_PIER, walk(-0.52, -0.7, DOCK.pier)],
        doing: [stayAt([-0.42, -0.7, DOCK.pier], "sit", 30, [1, -0.7])],
      },
      // The driver steps back onto the cushion. The stern's cushions have no way in that clears the seats' backs.
      { way: INTO_BOAT, doing: [stayAt([-1.57, -0.64, DOCK.boatSeat], "sit", 30, [-1.57, 1])] },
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
        way: [walk(0.7, 0.2, DOCK.snow), walk(1.58, 0.05, DOCK.snow)],
        doing: [
          stayAt([1.58, -0.45, DOCK.snow], "stand", 6, [1.58, -1.2]),
          stayAt([1.58, -0.45, DOCK.snow], "wave", 2, [1.58, -1.2]),
        ],
      },
    ],
  },
  // Playing with pets, and riding the ropes over the pool.
  petPark: {
    ways: [
      { door: [-0.5, -2.5], via: [[-0.2, -1.8]] },
      {
        door: [2.5, -1.5],
        via: [
          [1.75, -1.65],
          [1.2, -1.6],
        ],
      },
    ],
    hub: [0.2, -1.3],
    visits: [
      { doing: [{ ...stayAt([-0.75, -1.25], "pet", 14, [-0.75, -0.9]), gear: "pet" }], pets: true },
      { doing: [{ ...stayAt([0.6, -1.5], "pet", 14, [0.95, -1.3]), gear: "pet" }], pets: true },
      {
        way: [walk(-1.05, -0.55), walk(-1.05, -0.18, 0.08), walk(-1.05, 0.12, 0.24), walk(-0.66, 0.35, 0.38)],
        doing: [
          stayAt([-0.74, 0.2, 0.5], "sit", 1.5, [0.3, -0.8]),
          ...glide(
            [
              [-0.2, -0.3, 0.3],
              [0.25, -0.72, 0.2],
            ],
            "sit",
            1.6,
          ),
          walk(0.3, -0.95, 0.09),
        ],
        back: [],
      },
      {
        way: [walk(-1.05, -0.55), walk(-1.05, -0.18, 0.08), walk(-1.05, 0.12, 0.24), walk(-0.5, 0.5, 0.36)],
        doing: [
          walk(-0.24, 0.68, 0.4),
          walk(0.22, 0.7, 0.4),
          stayAt([0.6, 0.42, 0.37], "wave", 2, [0.1, -0.5]),
          walk(0.9, 0.12, 0.3),
          walk(1.16, -0.2, 0.24),
          walk(1.0, -0.9),
        ],
        back: [],
      },
    ],
  },
  // Skating round and round, and watching from the side.
  iceRink: {
    ways: [{ door: [0, -2], via: [] }],
    hub: [0, -1.3, 0.05],
    visits: [
      { way: [walk(0, -0.8, RINK)], doing: laps(0.85, 0.62, 8, false) },
      { way: [walk(0, -0.8, RINK)], doing: laps(0.6, 0.42, 8, true) },
      { way: [walk(0, -0.8, RINK)], doing: laps(0.36, 0.24, 10, false) },
      {
        way: [walk(-0.7, -1.32, 0.05)],
        doing: [stayAt([-0.7, -1.32, 0.05], "stand", 8, [-0.7, 0]), stayAt([-0.7, -1.32, 0.05], "wave", 2, [-0.7, 0])],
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
          stayAt([-1.2, -0.45, -1.2], "dance", 24, [-1.2, -2]),
          stayAt([-1.2, -0.45, -1.2], "wave", 2, [-1.2, -2]),
          stayAt([-0.8, 0.05, -1.2], "stand", 4, [0, -2]),
        ],
      },
      {
        doing: [
          stayAt([-0.4, -0.65, -1.2], "dance", 16, [-0.4, -2]),
          stayAt([-0.4, -0.65, -1.2], "sit", 10, [-0.4, -2]),
          stayAt([-0.4, -0.65, -1.2], "stand", 3, [-0.4, -2]),
        ],
      },
      {
        doing: [
          stayAt([0.4, -0.4, -1.2], "wave", 2, [0.4, -2]),
          stayAt([0.4, -0.4, -1.2], "dance", 24, [0.4, -2]),
          stayAt([0.75, 0, -1.2], "stand", 5, [0, -2]),
        ],
      },
    ],
  },
}

/** From the front of the Skate Park up both flights of stairs to the deck at the right of the half-pipe. */
function stairs(): Plan[] {
  return [
    walk(0.6, -1.9, 0.04),
    walk(1.3, -1.95, 0.04),
    walk(1.3, -1.3, 0.44),
    walk(1.5, -0.95, 0.44),
    walk(1.5, -0.38, 0.86),
    walk(1.55, -0.1, 0.89),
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

function toStep({ at, stay, ...how }: Plan, toIsland: ReturnType<typeof islandPoints>): Step {
  const step: Step = { ...toIsland(at), ...how }
  if (!stay) return step
  const look = toIsland(stay.look)
  const heading = Math.atan2(look.x - step.x, look.z - step.z)
  return { ...step, stay: { pose: stay.pose, seconds: stay.seconds, heading, aim: stay.aim } }
}
