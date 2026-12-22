import {
  glide,
  type Plan,
  type Plans,
  type Point,
  type Spot,
  stayAt,
  towards,
  type Vector,
  type Visit,
  walk,
} from "../plan"

// The Snow Forts, the Ice Rink and Sled Mountain.

/** Laps of an oval on the ice of the Ice Rink. */
function laps(wide: number, deep: number, count: number, clockwise: boolean): Plan[] {
  const POINTS = 20
  const points: Point[] = []
  for (let k = 1; k <= POINTS * count; k++) {
    const angle = -Math.PI / 2 + ((clockwise ? -1 : 1) * Math.PI * 2 * k) / POINTS
    points.push([wide * Math.cos(angle), deep * Math.sin(angle), RINK])
  }
  return glide(points, "skate", 2.3)
}

const RINK = 0.104

/** How far behind the middle of Sled Mountain its summit's middle is, BACK in blender/models/sledMountain.py. */
const SUMMIT_BACK = 1.15

/**
 * A point on Sled Mountain as `ground` in blender/models/sledMountain.py makes it where its runs are, which has no bumps:
 * an angle and 0 to 1 up.
 */
function hill(degrees: number, up: number): Vector {
  const around = (degrees * Math.PI) / 180
  const front = Math.max(0, -Math.sin(around)) ** 2
  const reach = 1.55 + 1.7 * (1 - up) ** (1.5 - 0.35 * front)
  return [reach * Math.cos(around), reach * Math.sin(around) + SUMMIT_BACK * up, 3.8 * up]
}

/**
 * How many rings Sled Mountain's slopes are made of, from the bottom to the top: `levels` in hill() in
 * blender/models/sledMountain.py, in the light model the game shows.
 */
const HILL_RINGS = 7
/**
 * The top of the snow on Sled Mountain's summit, as the model has it: hill() lays it at HEIGHT - 0.03 over the top ring
 * of the slopes, which is at HEIGHT, 3.8.
 */
const SUMMIT = 3.86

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

/**
 * Round the bottom wheel of the chairlift and up it, under the cable going up, low enough for the cable sloping down
 * behind to stay above the head. The cable's ends are those `lift_cables` in blender/models/sledMountain.py works out.
 */
function chairlift(): Plan[] {
  const [low, high] = [
    [3.172, -2.219, 0.95],
    [1.572, 1.331, 5.18],
  ] as const
  // A share of the way up the cable, and how far below it the penguin sits.
  const below = (t: number, drop: number): Point => [
    low[0] + (high[0] - low[0]) * t,
    low[1] + (high[1] - low[1]) * t,
    low[2] + (high[2] - low[2]) * t - drop,
  ]
  return [
    walk(3.15, -2.85),
    walk(3.25, -2.4),
    walk(3.05, -1.8),
    ...glide([below(0.11, 0.85), below(0.5, 0.75), below(0.92, 0.75)], "sit", 1, "chair"),
  ]
}

/** A point on the snow round the foot of Sled Mountain, clear of its slope: an angle, as for `hill`. */
function aroundFoot(degrees: number): Point {
  const around = (degrees * Math.PI) / 180
  return [3.43 * Math.cos(around), 3.43 * Math.sin(around)]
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
  const ABOVE = 0.03
  const foot: Spot = {
    at: [bottomX + rightAbove * ABOVE, bottomY + backAbove * ABOVE, bottomUp + upAbove * ABOVE],
    normal: [rightAbove, backAbove, upAbove],
  }
  const start: Point = [x * 0.84, y + 0.16 * (SUMMIT_BACK - y), SUMMIT] // a little in from the edge, toward the middle
  const back: Plan[] = []
  for (let at = degrees + 15; at <= -60; at += 15) back.push(walk(...aroundFoot(at)))
  const ride = [
    ...chairlift(),
    walk(0.95, 0.75, SUMMIT),
    walk(0.6, 0.4, SUMMIT), // behind the runs' signs
    { ...stayAt(start, "sit", 1.5, [x * 1.2, -3]), gear: "tube" as const },
    ...[lip, ...rings, foot].map(({ at, normal }): Plan => ({ at, normal, gait: "sit", speed: 3.2, gear: "tube" })),
    ...glide([aroundFoot(degrees)], "sit", 1.4, "tube"), // slowing down on level snow at the bottom
    ...back,
    walk(2.3, -3.15),
  ]
  return { doing: [...ride, ...ride], back: [] }
}

/** From the front of the Snow Forts round the right of the red fort's wall and turret, and of the snowman. */
const AROUND_RED_FORT = [walk(1.2, -2.72), walk(2.25, -2.72), walk(2.25, -1)]

/** On from there, between the forts and round the left of the blue fort's turret, to behind its wall. */
const BEHIND_BLUE_FORT = [
  walk(0.6, -0.55),
  walk(-1.05, 0.3),
  walk(-1.1, 0.75),
  walk(-0.95, 1.1),
  walk(-0.7, 1.25),
  walk(-0.4, 1.2),
]

/** Up the snow steps at the right of the red fort, onto its floor. */
const INTO_RED_FORT = [walk(0.29, -1.9, 0.03), walk(0.18, -1.88, 0.1), walk(0, -1.86, 0.135)]

/** Throws snowballs at the middle of the penguin on another spot. */
const throwAt = (from: Point, [x, y, up = 0]: Point): Plan => stayAt(from, "throw", 25, [x, y, up + 0.25])

/**
 * Where penguins throw from, two spots in the red fort and two behind the blue one: far enough back from the walls for
 * the snowballs to clear them, and behind low blocks of the blue one, so they can be seen over it.
 */
const RED_THROWERS: Point[] = [
  [-0.1, -2.1, 0.135],
  [-0.85, -2.1, 0.135],
]
const BLUE_THROWERS: Point[] = [
  [0, 1.1],
  [0.85, 0.95],
]
/** The target on the clock tower, in blender/models/snowForts.py. */
const TARGET: Point = [1.84, 1.58, 1.12]

export const SNOW: Plans = {
  // A snowball fight between the red fort in front and the blue one behind, and someone aiming at the clock's target.
  snowForts: {
    ways: [{ door: [0, -3.5], via: [] }],
    hub: [0.35, -2.6],
    visits: [
      { way: INTO_RED_FORT, doing: [throwAt(RED_THROWERS[0]!, BLUE_THROWERS[0]!)] },
      {
        way: [...INTO_RED_FORT, walk(-0.4, -1.72, 0.135), walk(-0.85, -1.8, 0.135)],
        doing: [throwAt(RED_THROWERS[1]!, BLUE_THROWERS[1]!)],
      },
      { way: [...AROUND_RED_FORT, ...BEHIND_BLUE_FORT], doing: [throwAt(BLUE_THROWERS[0]!, RED_THROWERS[0]!)] },
      {
        way: [...AROUND_RED_FORT, ...BEHIND_BLUE_FORT, walk(0.3, 1.15)],
        doing: [throwAt(BLUE_THROWERS[1]!, RED_THROWERS[1]!)],
      },
      { way: AROUND_RED_FORT, doing: [stayAt([1.65, -0.55], "throw", 20, TARGET)] },
    ],
  },
  // In through the open gate at the front, skating round and round, and watching from the side.
  iceRink: {
    ways: [{ door: [-0.5, -3], via: [[-0.5, -2.29, 0.05]] }],
    hub: [0, -2.29, 0.05],
    visits: [
      { way: [walk(0, -1.4, RINK)], doing: laps(1.85, 1.35, 5, false) },
      { way: [walk(0, -1.4, RINK)], doing: laps(1.35, 0.95, 6, true) },
      { way: [walk(0, -1.4, RINK)], doing: laps(0.8, 0.55, 8, false) },
      {
        way: [walk(-1.1, -2.29, 0.05)],
        doing: [stayAt([-1.1, -2.29, 0.05], "stand", 8, [-1.1, 0]), stayAt([-1.1, -2.29, 0.05], "wave", 2, [-1.1, 0])],
      },
    ],
  },
  // Up the chairlift and down a run on a tube, as in the sled race.
  sledMountain: {
    ways: [{ door: [3, -4], via: [] }],
    hub: [2.75, -3.1],
    visits: [sledRuns(-90), sledRuns(-120), sledRuns(-60)],
  },
}
