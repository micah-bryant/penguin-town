import { SEA_LEVEL } from "../coast"
import { arc, onItsBelly, type Plan, type Plans, type Point, stayAt, walk } from "../plan"

// The bare snow, and the sea off the edge of it. Where each of these is, is in src/sim/layout.ts. For what is done in the
// sea, y is 0 at the edge of the snow and the sea is in front, as the beach has it: see BEACH in
// src/sim/coast.ts.

/** How high the sea's floor is 0.6 out from the snow, where a penguin can still stand. */
const WADING = SEA_LEVEL - 0.16

/** A leap out of the water like a porpoise's, from just under its surface to just under it again. */
const porpoise = (from: Point, to: Point) =>
  arc([from[0], from[1], SEA_LEVEL - 0.05], [to[0], to[1], SEA_LEVEL - 0.05], 0.42, 6)

/** Into the sea on its belly, a round with two leaps, and back up the beach with a shake. */
function swim(): Plan[] {
  const [IN, SEA] = [0.95, SEA_LEVEL]
  const round: Point[] = [
    ...arc([0, 0.02, 0], [0, -IN, SEA - 0.05], 0.28, 5),
    [0.25, -1.5, SEA],
    [0.75, -1.95, SEA],
    ...porpoise([0.75, -1.95], [1.1, -2.75]),
    [0.95, -3.2, SEA],
    [0.4, -3.45, SEA],
    [-0.2, -3.4, SEA],
    ...porpoise([-0.2, -3.4], [-1.05, -3]),
    [-1.35, -2.6, SEA],
    [-1.3, -2.1, SEA],
    [-0.9, -1.7, SEA],
    [-0.4, -1.35, SEA],
    [0, -0.95, SEA],
  ]
  return [
    stayAt([0, 0.05], "stand", 1, [0, -5]),
    ...onItsBelly([0, 0.05, 0], round, "swim", [2, 2, 2, 2, 2, 1.1]),
    { at: [0, -0.6, WADING], speed: 0.6 },
    walk(0, -0.4, SEA_LEVEL),
    walk(0, -0.12, -0.03),
    stayAt([0, 0.15], "shiver", 1.8, [0, -5]),
  ]
}

/** Where a snowman is made, and from where its balls are rolled there. A penguin stops a little short of the first ball. */
const BUILT: Point = [0, 0.75]
const besideIt = (across: number): Point => [0, 0.75 - 0.23 - 0.06 - 0.13 - across]

/** Rolls a snowball along points, from nothing to so far across. */
const push = (points: Point[], across: number): Plan[] =>
  points.map((at, k) => ({ at, gait: "push", speed: 0.75, ball: 0.08 + ((across - 0.08) * (k + 1)) / points.length }))

/** Rolls three balls, each smaller than the last, puts them on each other, gives them a face, and steps back to look. */
function snowman(): Plan[] {
  const lifted = (across: number, stage: number): Plan[] => [
    { ...stayAt(besideIt(across), "lift", 1.2, BUILT), ball: across },
    { at: [0, 0.27], mark: stage },
  ]
  return [
    { ...walk(0.9, -0.5), mark: 0 },
    walk(1.1, 0.1),
    ...push(
      [
        [1.05, -0.35],
        [0.7, -0.85],
        [0.1, -1.05],
        [-0.55, -0.95],
        [-0.95, -0.55],
        [-0.8, -0.1],
        [-0.35, -0.15],
        [0, 0.39],
      ],
      0.46,
    ),
    { at: [0, 0.3], mark: 1 },
    walk(-0.6, -0.1),
    walk(-1.05, 0),
    ...push([[-0.95, -0.5], [-0.5, -0.9], [0, -0.7], besideIt(0.33)], 0.33),
    ...lifted(0.33, 2),
    walk(0.6, -0.1),
    ...push([[0.75, -0.5], [0.4, -0.75], [0, -0.5], besideIt(0.24)], 0.24),
    ...lifted(0.24, 3),
    { ...stayAt([0.2, 0.33], "decorate", 4, BUILT), mark: 4 },
    stayAt([0, -0.4], "stand", 2, BUILT),
    stayAt([0, -0.4], "wave", 2, BUILT),
  ]
}

export const GROUND: Plans = {
  swim: { ways: [{ via: [] }], hub: [0, 0.35], visits: [{ doing: swim(), back: [] }] },
  // Standing at the edge of the snow with a rod out over the beach.
  shoreFishing: {
    ways: [{ via: [] }],
    hub: [0, 0.5],
    visits: [{ doing: [stayAt([0, 0.08], "fish", 40, [0, -5])] }],
  },
  // Letting itself fall back into the snow, and getting up to look at what it has made.
  snowAngel: {
    ways: [{ via: [] }],
    hub: [0, -0.7],
    visits: [
      {
        trace: { kind: "angel", at: [0, -0.24], look: [0, -5] },
        doing: [
          { ...stayAt([0, -0.24], "stand", 0.6, [0, -5]), mark: 0 },
          { ...stayAt([0, -0.24], "angel", 11, [0, -5]), mark: 1 },
          stayAt([0, -0.24], "stand", 0.5, [0, -5]),
          stayAt([0, -0.62], "stand", 2.5, [0, 5]),
        ],
        back: [],
      },
    ],
  },
  // Rolling snowballs, and making a snowman of them.
  snowball: {
    ways: [{ via: [] }],
    hub: [0.9, -0.9],
    visits: [{ trace: { kind: "snowman", at: BUILT, look: [0, -5] }, doing: snowman(), back: [walk(0.5, -0.7)] }],
  },
}
