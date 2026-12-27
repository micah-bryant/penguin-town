import {
  glide,
  hopTo,
  onItsBelly,
  type PlacePlan,
  type Plan,
  type Plans,
  type Point,
  rolling,
  stayAt,
  type Visit,
  walk,
} from "../plan"
import type { Pose } from "../pose"
import { RALLY } from "../pose"

// What stands about on the island: seats, stalls, games, the cave and the slides.

/** With more to say about how it stays there: whether it is hidden, in time with others, or what color it holds. */
const staying = (plan: Plan, more: Partial<NonNullable<Plan["stay"]>>): Plan => ({
  ...plan,
  stay: { ...plan.stay!, ...more },
})

/** Sitting down on something from in front of it, and staring ahead. */
const sitDown = (seat: Point, from: Point, pose: Pose, seconds: number, look: Point): Visit => ({
  way: [walk(...from)],
  doing: [stayAt(seat, pose, seconds, look)],
})

/** Hopping up onto something and down again. */
const hopUp = (from: Point, to: Point, doing: Plan[], high?: number): Visit => ({
  way: [walk(...from)],
  doing: [
    ...hopTo(from, to, high).slice(0, -1),
    ...doing.map((plan, i) => (i === 0 ? Object.assign(plan, { gait: "hop", speed: 1.8 }) : plan)),
    ...hopTo(to, from, high),
  ],
})

/** The run of a snow slide, as run() in blender/models/snowSlide.py makes it: each corner of it from the top down. */
const SLIDE = { top: 0.62, start: 0.2, foot: -1.4, corners: 7 }
const RUN = Array.from({ length: SLIDE.corners }, (_, k): Point => {
  const share = 1 - (k + 1) / SLIDE.corners
  return [0, SLIDE.foot + (SLIDE.start - SLIDE.foot) * share, SLIDE.top * share ** 1.8 + 0.012]
})

/** The top of the bank of snow that a slide is in, BANK in src/sim/town.ts: up by its side, one is on that. */
const BANK = 0.13

/** Up the steps at the back, down on the belly, a little further on the flat, and round by the side again. */
function sliding(): Visit {
  const round = [
    walk(0.98, -1.75),
    walk(0.98, -0.95, BANK),
    walk(0.95, 1.3, BANK),
    walk(0.35, 1.68, BANK),
    walk(0, 1.6, BANK),
  ]
  const edge: Point = [0, 0.26, SLIDE.top]
  const down = [
    walk(0, 1.5, 0.155),
    walk(0, 0.62, SLIDE.top),
    stayAt(edge, "stand", 0.5, [0, -5]),
    ...onItsBelly(
      edge,
      [[0, 0.19, SLIDE.top], ...RUN, [0, -1.75], [0, -2.05], [0, -2.25]],
      "belly",
      [0.9, 1.5, 2.1, 2.6, 2.9, 3, 3, 2.9, 2.2, 1.3, 0.6],
    ),
    stayAt([0, -2.25], "stand", 0.7, [0, -5]),
  ]
  return { way: round, doing: [...down, ...round, ...down, ...round, ...down], back: [round[0]!] }
}

/** The top of the fallen log so far along it: it slopes down a little to the right. */
const LOG = (x: number): Point => [x, 0, 0.535 - 0.0437 * x]

const walkAlong = (xs: number[]) => glide(xs.map(LOG), "balance", 0.42)

/** Hops up onto the log, walks along it by some points, and hops off. */
const over = (from: Point, to: Point, xs: number[]) => [
  ...hopTo(from, LOG(xs[0]!), 0.34),
  ...walkAlong(xs.slice(1)),
  ...hopTo(LOG(xs.at(-1)!), to, 0.34),
]

/** Up onto one end of the log, along it with flippers out, and off the other end. */
function alongTheLog(): Visit {
  const [left, right]: Point[] = [
    [-1.28, 0],
    [1.28, 0],
  ] as Point[]
  const xs = [-0.7, -0.35, 0, 0.35, 0.7]
  return {
    way: [walk(-1.3, -0.45), walk(...left!)],
    doing: [
      ...over(left!, right!, xs),
      stayAt(right!, "wave", 1.5, [1.28, -5]),
      ...over(right!, left!, xs.toReversed()),
    ],
  }
}

/** The steps up the stands' aisle, one for each row. */
const upTo = (r: number): Point => [-0.98, -0.42 + 0.3 * r, 0.16 * (r + 1) + 0.01]

/** A seat in the stands: in which row, from the front, and how far along it. See build() in blender/models/bleachers.py. */
const inTheStands = (row: number, x: number): Visit => {
  const seat = (at: number): Point => [at, -0.35 + 0.3 * row, 0.16 * (row + 1)]
  return {
    way: [...Array.from({ length: row + 1 }, (_, r) => walk(...upTo(r))), walk(...seat(-0.7))],
    // The wave goes along the rows from one end to the other.
    doing: [staying(stayAt(seat(x), "cheer", 40, [x, -9]), { offset: (x + 1) * 0.35 })],
  }
}

/** Waiting in line, getting something over the counter, and eating it to one side. */
const buying = (line: Point, counter: Point, aside: Point, color: number): Visit => ({
  way: [walk(...line)],
  doing: [
    stayAt(line, "stand", 3, [counter[0], 5]),
    stayAt(counter, "talk", 3.5, [counter[0], 5]),
    staying(stayAt(aside, "snack", 11, [aside[0], -5]), { color }),
  ],
  back: [],
})

/** Up on the stand's floor behind the microphones, from the steps at its side. */
const commentating = (x: number, offset: number): Visit => ({
  way: [walk(1.32, 0.27), walk(0.72, 0.27, 0.36), walk(0.4, 0.22, 0.36)],
  doing: [staying(stayAt([x, 0.08, 0.36], "talk", 40, [x, -5]), { offset })],
})

/** Up and down through the manhole in the pavement: so far under it, it is out of sight, and halfway, it looks round. */
function downTheManhole(): Plan[] {
  const [deep, half]: Point[] = [
    [0, 0, -0.55],
    [0, 0, -0.15],
  ] as Point[]
  const under = (seconds: number) => staying(stayAt(deep!, "peek", seconds, [0, -5]), { hidden: true })
  const up = [
    { at: half!, gait: "peek", speed: 0.7 } as const,
    stayAt(half!, "peek", 4, [0, -5]),
    { at: deep!, gait: "peek", speed: 0.7 } as const,
  ]
  return [
    { at: [0, -0.3, 0.16], gait: "hop", speed: 1.4 },
    { at: [0, 0, 0.05], gait: "hop", speed: 1.4 },
    { at: deep!, gait: "peek", speed: 0.9 },
    under(5),
    ...up,
    under(3),
    ...up,
    under(6),
    ...up,
    under(2),
    { at: [0, 0, 0.04], gait: "peek", speed: 0.8 },
    { at: [0, -0.3, 0.15], gait: "hop", speed: 1.4 },
  ]
}

/** On its board up onto the top of the handrail, down along it and off its rolled end, then round again. */
function grinding(): Visit {
  const board = { gear: "skateboard", gait: "board" } as const
  const ride = (points: Point[], speed: number): Plan[] => points.map((at) => ({ at, speed, ...board }))
  const start: Point = [0, 1.7]
  const once = [
    ...ride(
      [
        [0, 1],
        [0, 0.82, 0.3],
        [0, 0.6, 0.62],
        [0, 0.42, 0.72],
        [0, 0.26, 0.66],
      ],
      2.6,
    ),
    ...ride(
      [
        [0, -0.11, 0.535],
        [0, -0.3, 0.47],
      ],
      1.7,
    ),
    ...ride(
      [
        [0, -0.5, 0.42],
        [0, -0.75, 0.2],
        [0, -0.9],
      ],
      2.4,
    ),
    ...ride([[0, -1.4]], 1.8),
  ]
  const round = ride([[0.6, -1.5], [0.75, -0.9], [0.75, 1.3], [0.4, 1.7], start], 1.4)
  return { way: round.slice(2), doing: [...once, ...round, ...once, ...round, ...once], back: [walk(0.6, -1.5)] }
}

/** Two on either side of the net. Each hits the ball halfway between the hits of the other, or keeps it up alone. */
const playing = (at: Point, look: Point, partner: number, offset: number): Plan =>
  staying(stayAt(at, "volley", 45, look), { partner, company: [partner], offset })
const [NEAR_SIDE, FAR_SIDE]: Point[] = [
  [-0.15, -0.62],
  [-0.15, 0.62],
] as Point[]

/** Sits by a fire with a marshmallow. */
const toasting = (way: Point[], seat: Point): Visit => ({
  way: way.map((at) => walk(...at)),
  doing: [stayAt(seat, "toast", 36, [0, 0])],
})

/**
 * On the chairs at a table outside, turned to it and a little to the front: SEAT and CHAIR in
 * blender/models/cafeTable.py.
 */
const atTable = (pose: Pose): PlacePlan => ({
  ...inFront(0.85),
  visits: [-1, 1].map((side) => {
    const seat: Point = [side * 0.408, 0.043, 0.17]
    return hopUp([side * 0.42, -0.52], seat, [staying(stayAt(seat, pose, 45, [0, -0.12]), { offset: side * 0.9 })], 0.2)
  }),
})

const behind = (away: number): Pick<PlacePlan, "ways" | "hub"> => ({
  ways: [{ via: [] }],
  hub: [0, away],
})
const inFront = (away: number): Pick<PlacePlan, "ways" | "hub"> => ({
  ways: [{ via: [] }],
  hub: [0, -away],
})

/** Where the wing chair in the log cabin is, and which way it faces: CHAIR_AT and SEAT in blender/models/logCabin.py. */
const CHAIR: Point = [-0.8, 0]
const beforeChair = (ahead: number, up?: number): Point => [CHAIR[0] + ahead * 0.643, CHAIR[1] - ahead * 0.766, up]
const CUSHION = beforeChair(0.15, 0.35)
/** How high the floor of the log cabin is, and the way in, over the edge of its base. */
const CABIN_FLOOR = 0.04
const INTO_THE_CABIN = walk(0.1, -0.9, CABIN_FLOOR)

/** With a mug in the wing chair by the fire, and then a book. */
const inTheWingChair = (): Visit => {
  const up = beforeChair(0.57, CABIN_FLOOR)
  return {
    way: [INTO_THE_CABIN, walk(...up)],
    doing: [
      ...hopTo(up, CUSHION, 0.24),
      stayAt(CUSHION, "drink", 24, beforeChair(5)),
      stayAt(CUSHION, "read", 24, beforeChair(5)),
      ...hopTo(CUSHION, up, 0.24),
    ],
  }
}

/**
 * The Lighthouse's gallery: where the middle of the tower is, how high the floor is, how far out one walks round it, and
 * how far out one stands at the rail to let others by. TOWER, FLOOR and RAIL are in blender/models/lighthouse.py.
 */
const TOWER_AT: Point = [0.02, 0.12]
const GALLERY = { up: 2.55, out: 0.53, rail: 0.65 }
/** A point on the gallery: so many degrees round it, from over the door to the right, and so far out from the middle. */
function onGallery(degrees: number, out = GALLERY.out): Point {
  const angle = (degrees * Math.PI) / 180
  return [TOWER_AT[0] + Math.sin(angle) * out, TOWER_AT[1] - Math.cos(angle) * out, GALLERY.up]
}

/** In at the door, up inside the tower, out onto the gallery, and round it to the last of these places. */
const upTheLighthouse = (round: number[], out: number, poses: [Pose, number][]): Visit => ({
  way: [
    walk(TOWER_AT[0], -0.72, 0.08),
    walk(TOWER_AT[0], TOWER_AT[1], 0.08),
    walk(TOWER_AT[0], TOWER_AT[1], GALLERY.up),
    walk(...onGallery(0)),
    ...round.map((degrees) => walk(...onGallery(degrees))),
  ],
  doing: poses.map(([pose, seconds]) =>
    stayAt(onGallery(round.at(-1)!, out), pose, seconds, onGallery(round.at(-1)!, 9)),
  ),
})

/** Where those who go on the guided tour wait before the booth, out of the way of others who come. */
const GUESTS_AT: Point[] = [
  [-0.25, -0.92],
  [0.6, -1.4],
  [-0.85, -1.35],
  [-1.02, -0.28],
]

export const PROPS: Plans = {
  lighthouse: {
    headcount: [1, 3],
    ...inFront(0.95),
    visits: [
      // At the telescope, over the bell's side; at the rail by the launch pad, out of the way of those who go round; and round at the back, over the sea.
      upTheLighthouse([-40, -78], GALLERY.out, [
        ["stand", 18],
        ["wave", 2],
        ["stand", 9],
      ]),
      upTheLighthouse([22], 0.7, [
        ["stand", 9],
        ["wave", 3],
        ["stand", 8],
      ]),
      upTheLighthouse([25, 55, 90, 130], GALLERY.rail, [
        ["stand", 14],
        ["cheer", 3],
        ["stand", 10],
      ]),
    ],
  },
  snowSlide: {
    pace: "run",
    ways: [{ via: [] }],
    hub: [0.98, -2.1],
    visits: [sliding()],
  },
  fallenLog: { ways: [{ via: [] }], hub: [-1.3, -0.6], visits: [alongTheLog()] },
  forestCave: {
    ways: [{ via: [] }],
    hub: [1, -1.45],
    visits: [
      {
        // In under the low arch, and a good way back into the rock, where nobody can see it.
        way: [walk(1, -1)],
        doing: [
          stayAt([1, -1], "stand", 1, [1, 5]),
          staying(stayAt([1, 0.45], "stand", 14, [1, -5]), { hidden: true }),
          stayAt([1, -1], "wave", 2, [1, -5]),
        ],
      },
    ],
  },
  stump: {
    ...inFront(0.75),
    visits: [hopUp([0, -0.62], [0, -0.13, 0.305], [stayAt([0, -0.13, 0.305], "sit", 24, [0, -5])], 0.2)],
  },
  bench: {
    ...inFront(0.75),
    visits: [
      sitDown([-0.19, -0.06, 0.235], [-0.19, -0.42], "sit", 28, [-0.19, -5]),
      sitDown([0.19, -0.06, 0.235], [0.19, -0.42], "read", 28, [0.19, -5]),
    ],
  },
  cafeTable: atTable("drink"),
  pizzaTable: atTable("eat"),
  // Facing the village's clearing, which is behind the rail.
  woodRail: {
    ways: [{ via: [] }],
    hub: [0, 0.6],
    visits: [-0.4, 0.4].map((x) => sitDown([x, 0.02, 0.172], [x, 0.4], "sit", 26, [x, 5])),
  },
  campfire: {
    headcount: [1, 3],
    ways: [{ via: [] }, { via: [[0.8, -0.8]] }],
    hub: [0, -1],
    visits: [
      toasting([[-0.45, -0.85]], [-0.27, -0.4, 0.13]),
      toasting(
        [
          [-0.9, -0.7],
          [-0.95, 0.3],
          [-0.55, 0.75],
        ],
        [-0.27, 0.4, 0.13],
      ),
      toasting([[0.6, -0.6]], [0.62, 0]),
    ],
  },
  bleachers: {
    headcount: [1, 4],
    ways: [{ via: [] }],
    hub: [-0.98, -0.78],
    visits: [inTheStands(0, 0.35), inTheStands(1, -0.25), inTheStands(1, 0.85), inTheStands(2, 0.3)],
  },
  stadiumBooth: {
    ways: [{ via: [] }, { via: [[1.5, -0.4]] }],
    hub: [1.5, 0.27],
    visits: [commentating(-0.55, 0), commentating(0, 2.4)],
  },
  snackStand: {
    ...inFront(0.95),
    visits: [
      buying([-0.55, -0.95], [-0.3, -0.62], [-0.95, -0.72], 0xfff0bd),
      buying([0.55, -0.95], [0.3, -0.62], [0.95, -0.72], 0xe08a3a),
    ],
  },
  fishDogCart: { ...inFront(0.95), visits: [buying([0.2, -0.95], [-0.1, -0.62], [-0.55, -0.75], 0xdba05a)] },
  // The guide by the bell, with a flag, and those who wait for the tour.
  toursBooth: {
    headcount: [1, 5],
    ...inFront(1.3),
    visits: [
      {
        way: [walk(0.65, -0.95)],
        doing: [
          staying(stayAt([0.62, -0.68], "guide", 200, [0, -1.9]), {
            tour: "guide",
            company: GUESTS_AT.map((_, i) => i + 1),
          }),
        ],
      },
      ...GUESTS_AT.map((at): Visit => ({
        doing: [staying(stayAt(at, "stand", 200, [0.62, -0.68]), { tour: "guest", company: [0] })],
      })),
    ],
  },
  picnicBlanket: {
    ways: [{ via: [] }],
    hub: [-0.95, 0],
    visits: [
      { doing: [staying(stayAt([-0.42, 0.2, 0.015], "read", 35, [-0.42, -5]), { color: 0xc8322b })] },
      { way: [walk(-0.85, -0.55), walk(-0.1, -0.55)], doing: [stayAt([0.06, -0.33, 0.015], "nap", 35, [0.06, -5])] },
    ],
  },
  // From behind, where there is room, so that they face the view.
  vegetableGarden: {
    ...behind(1),
    visits: [
      { doing: [-0.4, 0.05, 0.45].map((x) => staying(stayAt([x, 0.8], "dig", 9, [x, -5]), { color: 0x7d5a47 })) },
    ],
  },
  washtub: { ...behind(0.85), visits: [{ doing: [stayAt([0, 0.54], "wash", 26, [0, -5])] }] },
  bucket: {
    ...inFront(0.9),
    visits: [
      { way: [walk(0.62, -0.5)], doing: [staying(stayAt([0.62, 0.15], "dig", 26, [0.62, -5]), { color: 0xead9ae })] },
    ],
  },
  beachChair: {
    ...inFront(0.95),
    visits: [hopUp([0, -0.62], [0, 0.0, 0.16], [stayAt([0, 0.0, 0.16], "recline", 40, [0, -5])], 0.3)],
  },
  snowman: {
    ...inFront(1.25),
    visits: [
      {
        doing: [
          stayAt([0.12, -0.6], "decorate", 6, [0, 0]),
          stayAt([0, -1.2], "stand", 2.5, [0, 0]),
          stayAt([-0.12, -0.6], "decorate", 4, [0, 0]),
          stayAt([0, -1.2], "wave", 2, [0, 0]),
        ],
      },
    ],
  },
  giantSnowman: {
    headcount: [1, 3],
    ...inFront(1.35),
    visits: [
      {
        // Rolls a ball of snow, puts it on and pats it smooth, here and there.
        way: [walk(1.25, -1.35)],
        doing: [
          ...rolling(
            [
              [1.6, -1.75],
              [0.9, -2],
              [0.1, -1.8],
              [-0.35, -1.35],
            ],
            0.34,
          ),
          { ...stayAt([-0.35, -1.33], "lift", 1.2, [0, 0]), ball: 0.34 },
          stayAt([-0.3, -0.98], "decorate", 9, [0, 0]),
          stayAt([0.35, -0.98], "decorate", 6, [0, 0]),
          stayAt([0, -1.7], "stand", 3, [0, 0]),
        ],
      },
      // Tries to hit its hat.
      { way: [walk(-0.3, -1.7)], doing: [stayAt([-0.35, -2], "throw", 21, [0.1, -0.35, 2.55])] },
      {
        way: [walk(-0.8, -1.5)],
        doing: [
          stayAt([-0.95, -1.8], "stand", 7, [0, 0]),
          stayAt([-0.95, -1.8], "wave", 2, [0, 0]),
          stayAt([-0.95, -1.8], "dance", 8, [0, 0]),
        ],
      },
    ],
  },
  logCabin: {
    headcount: [2, 4],
    ...inFront(1.7),
    visits: [
      inTheWingChair(),
      {
        way: [INTO_THE_CABIN, walk(0.45, -0.45, CABIN_FLOOR)],
        doing: [stayAt([0.67, 0.08, CABIN_FLOOR], "toast", 36, [0.88, 0.56])],
      },
      {
        // Hangs something on the tree, and looks at it.
        way: [INTO_THE_CABIN],
        doing: [
          stayAt([0.16, -0.2, CABIN_FLOOR], "decorate", 6, [-0.28, 0.62]),
          stayAt([0.2, -0.48, CABIN_FLOOR], "stand", 4, [-0.28, 0.62]),
          stayAt([0.16, -0.2, CABIN_FLOOR], "decorate", 4, [-0.28, 0.62]),
        ],
      },
      {
        // Behind the camera, which looks at the chair.
        way: [walk(1.07, -1.6)],
        doing: [
          stayAt([1.07, -1.1], "stand", 8, CHAIR),
          stayAt([1.07, -1.1], "wave", 2, CHAIR),
          stayAt([1.07, -1.1], "stand", 6, CHAIR),
        ],
      },
    ],
  },
  manhole: { ...inFront(0.7), visits: [{ doing: downTheManhole() }] },
  stairRail: {
    ways: [{ via: [] }],
    hub: [0.75, -1.5],
    visits: [grinding()],
  },
  volleyball: {
    pace: "run",
    ways: [{ via: [] }],
    hub: [1.2, 0],
    visits: [
      { way: [walk(0.95, -0.62)], doing: [playing(NEAR_SIDE!, FAR_SIDE!, 1, 0)] },
      { way: [walk(0.95, 0.62)], doing: [playing(FAR_SIDE!, NEAR_SIDE!, 0, RALLY / 2)] },
    ],
  },
}
