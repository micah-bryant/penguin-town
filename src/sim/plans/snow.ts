import { catalogEntry } from "../catalog"
import type { Side } from "../hockey"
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
  withCompany,
} from "../plan"

// The Snow Forts, the Ice Rink and Sled Mountain.

/** How high the ice of the Ice Rink is. */
const ICE = 0.054
/** Just inside its front gate. */
const ONTO_THE_ICE: Plan = { at: [0, -1.72, ICE], gait: "hockey", speed: 1.5 }

/** Plays hockey for some time, from a point on the ice on. It ends up somewhere else, and goes to the gate from there. */
const playingHockey = (x: number, y: number, shoots: Side, seconds: number): Visit => ({
  way: [walk(...ONTO_THE_ICE.at)],
  doing: [
    {
      at: [x, y, ICE],
      gait: "hockey",
      speed: 1.5,
      stay: { pose: "hockey", seconds, look: [shoots * 3, y], shoots },
    },
  ],
  back: [ONTO_THE_ICE],
})

/** How far behind the middle of Sled Mountain its summit's middle is, BACK in blender/models/sledMountain.py. */
const SUMMIT_BACK = 1.15

/** A run down Sled Mountain, from RUNS in blender/models/sledMountain.py: an angle, how far it swings, and from where. */
interface Run {
  angle: number
  swing: number
  start: number
}
const RUNS: Run[] = [
  { angle: -91, swing: 5, start: 0 },
  { angle: -125, swing: 6, start: 1 },
  { angle: -60, swing: 5, start: 0.6 },
]

/** The angle round the hill of the middle of a run, 0 to 1 up. */
const middleOf = ({ angle, swing, start }: Run, up: number) => angle + swing * Math.sin(Math.PI * (2.2 * up + start))

/** A point on Sled Mountain as `ground` in blender/models/sledMountain.py makes it on a run: its angle and 0 to 1 up. */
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
const HILL_RINGS = 9
/** The top of the level snow on Sled Mountain's summit, over the top ring of the slopes, which is at 3.8. */
const SUMMIT = 3.86

/** The middle of a run, 0 to 1 up, and which way its slope faces there. */
function onRun(run: Run, up: number): Spot {
  const NEAR = 1e-3
  const degrees = middleOf(run, up)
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
    [3.332, -2.17, 1.25],
    [1.793, 1.028, 5.48],
  ] as const
  // A share of the way up the cable, and how far below it the penguin sits.
  const below = (t: number, drop: number): Point => [
    low[0] + (high[0] - low[0]) * t,
    low[1] + (high[1] - low[1]) * t,
    low[2] + (high[2] - low[2]) * t - drop,
  ]
  // The chair is as large as the penguin in it, DROP in blender/models/liftChair.py under the cable.
  const DROP = 0.84 / catalogEntry("sledMountain").size
  return [
    walk(3.15, -2.85),
    walk(3.3, -2.4),
    walk(3.22, -1.98),
    ...glide([below(0.17, DROP + 0.1), below(0.5, DROP), below(0.92, DROP)], "sit", 1.3, "chair"),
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
 * Throws snowballs at the middle of the penguin on another spot, which is there on the visit of that number, for as long as
 * MEETINGS says.
 */
const throwAt = (from: Point, [x, y, up = 0]: Point, company: number): Plan =>
  withCompany(stayAt(from, "throw", 25, [x, y, up + 0.17]), company)

/** Where two penguins throw snowballs at each other on Sled Mountain's summit. */
const [LEFT_THROWER, RIGHT_THROWER]: [Point, Point] = [
  [-0.42, 0.62, SUMMIT],
  [0.75, 1.1, SUMMIT],
]

/** Sits down on the bench there for a while, `bench` in blender/models/sledMountain.py, and looks out over the island. */
const ON_THE_BENCH = [
  walk(-0.55, 0.27, SUMMIT),
  walk(-1.1, 1.08, SUMMIT),
  stayAt([-1.01, 1.33, SUMMIT + 0.17], "sit", 20, [-1.45, 0.35]),
  walk(-1.1, 1.08, SUMMIT),
  walk(-0.55, 0.27, SUMMIT),
]

/**
 * Twice up the lift, along the top and down one of the runs on a tube, then round its foot back to the lift. The first
 * time up it stops at the top for something else. The runs are followed ring by ring, as the model is made, so the tube
 * keeps to the snow.
 */
function sledRuns(run: Run, atTheTop: Plan[]): Visit {
  const [top, end] = [middleOf(run, 1), middleOf(run, 0)]
  const rings = Array.from({ length: HILL_RINGS }, (_, k) => onRun(run, (HILL_RINGS - 1 - k) / HILL_RINGS))
  const [first] = rings as [Spot]
  // Leaning halfway where level snow tips over onto the slope at the top and where the slope meets it at the bottom,
  // going over the top ring just under the summit's snow, and a little above the corner at the bottom, which a round
  // tube can't reach into.
  const [x, y] = hill(top, 1)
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
  for (let at = end + 15; at <= -60; at += 15) back.push(walk(...aroundFoot(at)))
  const ride = (stop: Plan[]) => [
    ...chairlift(),
    walk(0.95, 0.42, SUMMIT),
    ...stop,
    walk(0.6, 0.4, SUMMIT), // behind the runs' signs
    { ...stayAt(start, "sit", 1.5, [x * 1.2, -3]), gear: "tube" as const },
    ...[lip, ...rings, foot].map(({ at, normal }): Plan => ({ at, normal, gait: "sit", speed: 3.2, gear: "tube" })),
    ...glide([aroundFoot(end)], "sit", 1.4, "tube"), // slowing down on level snow at the bottom
    ...back,
    walk(2.3, -3.15),
  ]
  return { doing: [...ride(atTheTop), ...ride([])], back: [] }
}

/** From the front of the Snow Forts round the turret at the right end of the red one. */
const PAST_RED_FORT = [walk(0.95, -2.5), walk(0.9, -1.8)]

/** On from there, between the forts and round the turret at the left end of the blue one, to behind its wall. */
const BEHIND_BLUE_FORT = [walk(-0.95, 0.4), walk(-0.95, 1.05), walk(-0.72, 1.56), walk(-0.1, 1.56)]
/** The other way round to there: past the snowman and round the right end of the wall. */
const ROUND_BLUE_FORT = [walk(1.6, -1.2), walk(2.2, 0), walk(2.15, 0.6), walk(1.8, 0.95)]

/** Past the turret and up the snow steps at the right of the red fort, onto its floor. */
const PAST_THE_TURRET = walk(-0.1, -2.72)
const INTO_RED_FORT = [
  PAST_THE_TURRET,
  walk(-0.75, -2.68),
  walk(-1.1, -2.41, 0.02),
  walk(-1.23, -2.32, 0.085),
  walk(-1.36, -2.23, 0.13),
]

/**
 * Where penguins throw from: the first two in the red fort, on its floor and behind its lower wall, and the others behind
 * the blue one. All are far enough back from the walls for the snowballs to clear them.
 */
const RED_THROWERS: Point[] = [
  [-1.63, -1.74, 0.13],
  [-0.71, -2.26],
]
const BLUE_THROWERS: Point[] = [
  [0.65, 1.01],
  [1.4, 0.56],
]
/** The target on the clock tower, in blender/models/snowForts.py. */
const TARGET: Point = [2.42, 1.7, 1.12]

export const SNOW: Plans = {
  // A snowball fight between the red fort in front and the blue one behind, and someone aiming at the clock's target.
  snowForts: {
    headcount: [3, 5],
    ways: [{ door: [0, -3.5], via: [] }],
    hub: [0.3, -2.72],
    visits: [
      { way: INTO_RED_FORT, doing: [throwAt(RED_THROWERS[0]!, BLUE_THROWERS[0]!, 2)] },
      { way: [PAST_THE_TURRET, walk(-0.6, -2.62)], doing: [throwAt(RED_THROWERS[1]!, BLUE_THROWERS[1]!, 3)] },
      { way: [...PAST_RED_FORT, ...BEHIND_BLUE_FORT], doing: [throwAt(BLUE_THROWERS[0]!, RED_THROWERS[0]!, 0)] },
      { way: [...PAST_RED_FORT, ...ROUND_BLUE_FORT], doing: [throwAt(BLUE_THROWERS[1]!, RED_THROWERS[1]!, 1)] },
      { way: PAST_RED_FORT, doing: [stayAt([1, -1], "throw", 20, TARGET)] },
    ],
  },
  // In through the open gate at the front to play hockey, three to each goal, or to watch from beside it.
  iceRink: {
    headcount: [4, 7],
    ways: [{ door: [-0.5, -3], via: [[-0.5, -2.32]] }],
    hub: [0, -2.32],
    visits: [
      playingHockey(-0.45, 0, 1, 80),
      playingHockey(0.45, 0.1, -1, 95),
      playingHockey(-1.7, 0, 1, 110),
      playingHockey(1.7, 0, -1, 70),
      playingHockey(-1, 0.9, 1, 60),
      playingHockey(1, -0.8, -1, 100),
      {
        way: [walk(-1.1, -2.32)],
        doing: [stayAt([-1.1, -2.32], "stand", 14, [-0.4, 0]), stayAt([-1.1, -2.32], "wave", 2, [-0.4, 0])],
      },
    ],
  },
  // Up the chairlift, a while at the top, and down a run on a tube, as in the sled race.
  sledMountain: {
    headcount: [2, 3],
    ways: [{ door: [3, -4], via: [] }],
    hub: [2.75, -3.1],
    visits: [
      sledRuns(RUNS[0]!, ON_THE_BENCH),
      sledRuns(RUNS[1]!, [throwAt(LEFT_THROWER, RIGHT_THROWER, 2)]),
      sledRuns(RUNS[2]!, [throwAt(RIGHT_THROWER, LEFT_THROWER, 1)]),
    ],
  },
}
