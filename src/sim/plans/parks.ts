import { PET_DISTANCE } from "../cast"
import { catalogEntry } from "../catalog"
import {
  type PetPlan,
  type Plan,
  type Plans,
  playAt,
  inItsLap,
  type Point,
  type Spot,
  stayAt,
  walk,
  withPet,
  glide,
} from "../plan"

// The Skate Park and the Pet Park.

/** Pushing along level ground on a skateboard. */
const ROLLING = { gait: "board", speed: 1.2, gear: "skateboard" } as const
const roll = (...at: Point): Plan => ({ at, ...ROLLING })
/** With the skateboard under its arm. */
const carry = (...at: Point): Plan => ({ at, gear: "skateboard" })

/**
 * On a board along points of a surface, from standing still at the first to standing still at the last, and in between
 * as fast as the drop makes it. If one end is lower, it loses or gains the rest evenly on the way.
 */
function skateAlong(spots: Spot[]): Plan[] {
  const heights = spots.map(({ at }) => at[2] ?? 0)
  const [start, end] = [heights[0]!, heights.at(-1)!]
  const speeds = heights.map((height, k) => {
    const from = start + ((end - start) * k) / (heights.length - 1)
    return 5 * Math.sqrt(Math.max(0, from - height))
  })
  return spots.slice(1).map(({ at, normal }, k) => ({
    at,
    normal,
    gait: ROLLING.gait,
    gear: ROLLING.gear,
    speed: Math.max(0.7, (speeds[k]! + speeds[k + 1]!) / 2),
  }))
}

/**
 * From the middle of the half-pipe of the Skate Park, `y` toward its back, rolling out to the corner of its surface `out`
 * from the middle on the left; then back and forth between that and the same on the right, and back down to the middle.
 */
const halfPipe = (y: number, out: number, passes: number) => [
  ...skateAlong(corners(y, 0, -out)),
  ...passesFromLeft(y, out, passes),
]

/** Back and forth across the half-pipe from the corner `out` on the left, ending back down in the middle. */
function passesFromLeft(y: number, out: number, passes: number): Plan[] {
  const turns = Array.from({ length: passes + 1 }, (_, pass) => (pass % 2 ? out : -out))
  return [...turns, 0].slice(1).flatMap((to, pass) => skateAlong(corners(y, turns[pass]!, to)))
}

/** The corners of the half-pipe's surface from one to another, both included, as `pipe` numbers them. */
function corners(y: number, from: number, to: number): Spot[] {
  const step = Math.sign(to - from)
  return Array.from({ length: Math.abs(to - from) + 1 }, (_, k) => pipe(from + k * step, y))
}

/** The half-pipe of the Skate Park: HIGH, HALF and FLAT in blender/models/skatePark.py. */
const PIPE = { high: 1.02, half: 1.7, flat: 0.52 }
/**
 * Heights from blender/models/skatePark.py, to keep in step with it: floor the lowest part of the half-pipe and the
 * ground round it, landing the one between the flights of stairs, deck the top beside the half-pipe, bench the seat there.
 */
const PARK = { floor: 0.04, landing: 0.55, deck: 1.09, bench: 1.27 }

/**
 * A corner of the surface of the half-pipe as `_pipe` in blender/models/skatePark.py makes it, at `y`:
 * 0 in the middle, up to 8 at the top on the right, and down to -8 on the left. 8 is half its STEPS there.
 */
function pipe(corner: number, y: number): Spot {
  const t = corner / 8
  const side = Math.max(0, Math.abs(t) - 0.34) / 0.66
  const a = (side * Math.PI) / 2
  const curve = PIPE.half - PIPE.flat
  const x = side ? Math.sign(t) * (PIPE.flat + curve * Math.sin(a)) : (t / 0.34) * PIPE.flat
  const [right, up] = [-Math.sign(t) * PIPE.high * Math.sin(a), curve * Math.cos(a)]
  const length = Math.hypot(right, up)
  return { at: [x, y, PIPE.high * (1 - Math.cos(a)) + PARK.floor], normal: [right / length, 0, up / length] }
}

/** On the level floor of the Skate Park. */
const onFloor = (x: number, y: number): Spot => ({ at: [x, y, PARK.floor], normal: [0, 0, 1] })

/**
 * The small ramps at the front of the Skate Park, from left to right: down the quarter pipe, along the floor, and over
 * the hump. SMALL in blender/models/skatePark.py, but for its flat left end.
 */
const RAMPS: (readonly [x: number, up: number])[] = [
  ...hollow([-2.49, 0.6], [-1.86, 0.045]),
  ...hollow([-1.62, 0.045], [-1.02, 0.6]),
  ...hollow([-0.75, 0.6], [0.33, 0.045]),
]

/** A hollow curve between a high point and a low one, both included, as `_slope` in blender/models/skatePark.py makes it. */
function hollow([x1, up1]: readonly [number, number], [x2, up2]: readonly [number, number]) {
  return Array.from({ length: 5 }, (_, k): [number, number] => {
    const [sin, cos] = [Math.sin((Math.PI * k) / 8), Math.cos((Math.PI * k) / 8)]
    const [across, down] = up1 > up2 ? [1 - cos, sin] : [sin, 1 - cos]
    return [x1 + (x2 - x1) * across, up1 + (up2 - up1) * down]
  })
}

/** The corners of the small ramps from one to another, both included, by their number in RAMPS. */
function rampCorners(y: number, from: number, to: number): Spot[] {
  const step = Math.sign(to - from)
  return Array.from({ length: Math.abs(to - from) + 1 }, (_, i) => {
    const k = from + i * step
    const [before, here, after] = [RAMPS[k - 1] ?? RAMPS[k]!, RAMPS[k]!, RAMPS[k + 1] ?? RAMPS[k]!]
    // Halfway between the ways the flat pieces on either side of the corner face.
    const [left, right] = [facing(before, here), facing(here, after)]
    const [x, up] = [left[0] + right[0], left[1] + right[1]]
    const length = Math.hypot(x, up)
    return { at: [here[0], y, here[1]], normal: [x / length, 0, up / length] }
  })
}

/** The way a flat piece between two points of a ramp faces. */
function facing([x1, up1]: readonly [number, number], [x2, up2]: readonly [number, number]): [number, number] {
  const length = Math.hypot(x2 - x1, up2 - up1) || 1
  return [-(up2 - up1) / length, (x2 - x1) / length]
}

/**
 * Back and forth between the quarter pipe and the hump, as high on both, then over the hump and out to the hub: from the
 * middle of the floor between the two.
 */
function smallRamps(y: number, passes: number): Plan[] {
  const [QUARTER, HUMP, TOP] = [1, 8, 9] // corners of RAMPS: near the top of each, and the top of the hump
  const between = Array.from({ length: passes }, (_, pass) =>
    skateAlong(pass % 2 ? rampCorners(y, HUMP, QUARTER) : rampCorners(y, QUARTER, HUMP)),
  )
  return [
    ...skateAlong([onFloor(-1.74, y), ...rampCorners(y, 4, QUARTER)]),
    ...between.flat(),
    ...skateAlong(rampCorners(y, passes % 2 ? HUMP : QUARTER, TOP)),
    ...skateAlong([...rampCorners(y, TOP, RAMPS.length - 1), onFloor(0.5, y), onFloor(0.7, -1.75)]),
  ]
}

/** From the Skate Park's hub in at the front of its half-pipe, onto the flat floor. */
const INTO_PIPE = [roll(0.42, -0.75, PARK.floor), roll(0, 0.2, PARK.floor)]

/**
 * Where penguins stand beside the foot of the Pet Park's slide, and where their pets land next to them. SLIDE is the
 * trough from the top down: `path` in slide() in blender/models/petPark.py, turned and put where SLIDE there has it.
 */
const SLIDE_FOOT: Point = [-1.13, -1.82]
const LANDING: Point = [-1.37, -1.8]
const SLIDE: Point[] = [
  [-2.542, 0.047, 1.13],
  [-2.455, -0.153, 0.92],
  [-2.356, -0.363, 0.7],
  [-2.24, -0.59, 0.46],
  [-2.095, -0.832, 0.28],
  [-1.922, -1.086, 0.16],
  [-1.749, -1.317, 0.13],
  [-1.574, -1.536, 0.15],
]
/** Where a pet is beside a penguin at the Pet Park that plays with it, on the side of a point: as near as anywhere. */
function beside([x, y, up = 0]: Point, [toX, toY, toUp = up]: Point): Point {
  const share = PET_DISTANCE / catalogEntry("petPark").size / Math.hypot(toX - x, toY - y)
  return [x + (toX - x) * share, y + (toY - y) * share, toUp]
}
const playBeside = (at: Point, seconds: number, side: Point): Plan => playAt(at, seconds, beside(at, side))

/** From the slide's foot round to its top, by the stone steps and the stump behind it, then down it and off its end. */
const DOWN_THE_SLIDE: PetPlan[] = [
  [[-1.02, -1.45]],
  [[-1.0, -1.1]],
  [[-1.55, -0.62]],
  [[-1.6, 0.08, 0.45]],
  [[-1.72, 0.25, 0.45]],
  [[-2, 0.38, 0.84]], // leaping, not climbing
  [[-2.34, 0.5, 0.81]],
  [[-2.42, 0.36, 1.15]],
  ...SLIDE.map((at, k): PetPlan => (k ? [at, 2.4] : [at])),
  [LANDING],
]

/**
 * From the front of the Skate Park up both flights of stairs to the deck at the right of the half-pipe, keeping to the
 * left of each flight's handrail, with the skateboard under the arm.
 */
function stairs(): Plan[] {
  return [
    roll(0.9, -2.82, PARK.floor),
    roll(1.55, -2.82, PARK.floor),
    carry(1.55, -2.65, PARK.floor),
    carry(1.55, -1.85, PARK.landing),
    carry(1.65, -1.6, PARK.landing),
    carry(1.98, -1.54, PARK.landing),
    carry(2.0, -0.45, PARK.deck),
    carry(2.05, -0.1, PARK.deck),
  ]
}

/** Where the first rope ends, over the sand. */
const IN_THE_SAND: Point = [0.2, -1.36, 0.11]

/** Up the Pet Park's stone steps and onto the platform that the ropes start from. */
const UP_TO_THE_PLATFORM = [
  walk(-1.6, -0.65),
  walk(-1.6, 0.08, 0.45),
  walk(-1.6, 0.2, 0.45),
  walk(-1.33, 0.32, 0.56),
  walk(-1.05, 0.46, 0.57),
]

export const PARKS: Plans = {
  // Skateboarding in the half-pipe and on the small ramps, and resting on the deck with the board at its feet.
  skatePark: {
    pace: "run",
    headcount: [3, 5],
    ways: [
      { door: [0.5, -3.5], via: [[0.5, -2.85, PARK.floor]] },
      {
        door: [1.5, -3.5],
        via: [
          [1.5, -2.88, PARK.floor],
          [0.9, -2.85, PARK.floor],
        ],
      },
    ],
    hub: [0.7, -1.75, PARK.floor],
    ride: ROLLING,
    visits: [
      { way: INTO_PIPE, doing: halfPipe(0.2, 6, 16) },
      { way: [...INTO_PIPE, roll(0, 1.65, PARK.floor)], doing: halfPipe(1.65, 5, 16) },
      {
        way: stairs(),
        doing: [
          { ...stayAt([1.85, 0.93, PARK.deck], "stand", 3, [0, 0.93]), gear: "skateboard" },
          { ...stayAt([1.85, 0.93, PARK.deck], "wave", 2, [0, 0.93]), gear: "skateboard" },
          // Dropping in over the edge of the deck and across, then back and forth as from the middle.
          ...skateAlong([
            { at: [1.85, 0.93, PARK.deck], normal: [0, 0, 1] },
            { at: [1.69, 0.93, PARK.deck], normal: [0, 0, 1] },
            ...corners(0.93, 7, -6),
          ]),
          ...passesFromLeft(0.93, 6, 12),
        ],
        back: INTO_PIPE.toReversed(),
      },
      {
        way: stairs(),
        doing: [{ ...stayAt([2.43, 1.91, PARK.bench], "sit", 16, [2.43, 0]), gear: "skateboard" }],
      },
      {
        // Round behind the small ramps to the floor between them.
        way: [roll(0.42, -0.715, PARK.floor), roll(-1.74, -0.715, PARK.floor), roll(-1.74, -1.5, PARK.floor)],
        doing: smallRamps(-1.5, 12),
        back: [],
      },
    ],
  },
  // Everything here is done with a pet: a penguin's own, or the one that lives by it. They play, ride the ropes over the
  // pool, go along the boardwalk, and the pet goes down the slide.
  petPark: {
    pace: "run",
    headcount: [3, 5],
    ways: [
      {
        door: [-0.5, -3.5],
        via: [
          [-0.3, -2.7],
          [-0.2, -2.2],
        ],
      },
      {
        door: [3.5, -2.5],
        via: [
          [2.65, -2.5],
          [1.8, -2.45],
          [1.15, -2.25],
        ],
      },
    ],
    hub: [0.3, -1.95],
    visits: [
      { pet: { home: [-1.8, -2.25], look: [-1, -3] }, doing: [playBeside([-0.52, -1.66], 14, [-0.16, -1.64])] },
      { pet: { home: [1.17, -1.93], look: [0.9, -3] }, doing: [playBeside([0.84, -1.74], 14, [0.51, -1.87])] },
      {
        // Straight up the stone steps and onto the platform behind the seat. The pet goes round the penguin onto the
        // seat, and into its lap as it sits down there. Then they go along under the rope, letting go over the sand, and
        // play there. The seat and the rope are SEAT and the first of ROPES in blender/models/petPark.py: the rope runs
        // from -1.11, 0.54 at the top to the post at 0.18, -1.19.
        pet: { home: [-0.95, -1.2], look: [-0.8, -3] },
        way: UP_TO_THE_PLATFORM,
        doing: [
          withPet(stayAt([-1.05, 0.46, 0.57], "stand", 1, [-0.852, 0.194]), [
            [[-1.2, 0.25, 0.57]],
            [[-1.15, 0.27, 0.86]], // leaping, not climbing
            [[-0.8, 0.12, 0.81]],
          ]),
          inItsLap(stayAt([-0.852, 0.194, 0.8], "sit", 1.5, [0.18, -1.19])),
          ...glide([[-0.465, -0.325, 0.66], [-0.078, -0.844, 0.45], IN_THE_SAND], "sit", 2).map(inItsLap),
          playAt(IN_THE_SAND, 8, beside(IN_THE_SAND, [0.5, -1.44]), [[beside(IN_THE_SAND, [0.5, -1.44])]]),
        ],
        back: [walk(0.27, -1.62, 0.1)],
      },
      {
        // Over the boulder at the end of the boardwalk, and along it to play beside the hollow trunk.
        pet: { home: [1.4, -1.1], look: [1.7, -3], meet: [1.55, -1.9] },
        way: [
          walk(1.15, -2.25),
          walk(1.55, -1.9),
          walk(1.57, -1.35),
          walk(1.76, -0.9, 0.29),
          walk(1.8, -0.78, 0.3),
          walk(1.75, -0.33, 0.34),
          walk(1.35, 0.18, 0.43),
        ],
        doing: [playBeside([0.93, 0.57, 0.53], 10, [1.17, 0.34, 0.47])],
      },
      {
        // The pet goes round and down the slide to the penguin at its foot, three times.
        pet: { home: [-0.5, -2.4], look: [-0.5, -4] },
        way: [walk(-0.5, -2.12), walk(...SLIDE_FOOT)],
        doing: Array.from({ length: 3 }, () => [
          withPet(stayAt(SLIDE_FOOT, "wave", 4, SLIDE[3]!), DOWN_THE_SLIDE),
          playAt(SLIDE_FOOT, 3, LANDING),
        ]).flat(),
      },
      {
        // Over the platform, and down the steps behind it to the opening in the fence.
        pet: { home: [0.4, 1.6], look: [0, -3], meet: [-0.95, 1.87] },
        way: [...UP_TO_THE_PLATFORM, walk(-0.95, 0.93, 0.57), walk(-0.95, 1.87)],
        doing: [
          stayAt([-0.42, 2.5], "wave", 3, [-0.42, 9]),
          playBeside([-0.42, 2.2], 14, [-0.08, 2.32]),
          stayAt([-0.42, 2.5], "stand", 5, [-0.42, 9]),
        ],
      },
    ],
  },
}
