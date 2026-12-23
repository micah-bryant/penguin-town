import { BERTH, BOAT_SIZE, HITCH, KEEL, TUBE_PLACE } from "../boat"
import { catalogEntry, type ThingType } from "../catalog"
import { SEA_LEVEL } from "../coast"
import { aboard, glide, hopTo, type Plans, type Point, stayAt, type Visit, walk, withCompany } from "../plan"

// The Cove, the Dock, the Dojo's rock and the Iceberg.

/** How high the sea is in the units of a model that stands in it. */
const seaAt = (type: ThingType) => SEA_LEVEL / catalogEntry(type).size

/** The top of the Iceberg, TOP in blender/models/iceberg.py. */
const ICEBERG = seaAt("iceberg") + 0.6

/**
 * Heights from blender/models/cove.py, to keep in step with it: beach the island's snow, path STAIR_TOP on the
 * staircase at the back, log the top of a log (twice LOG), deck the boards of the round deck (DECK_FLOOR), chair the seats of
 * its chairs (that + DECK_SEAT), and hop just under that, for where a penguin is beside a chair as it hops up onto it.
 */
const COVE = { beach: 0, path: 0.045, log: 0.17, deck: 0.1, hop: 0.24, chair: 0.28 }
const COVE_SEA = seaAt("cove")

/** From the Cove's middle up past the towels and behind the logs round the fire, to the foot of its staircase. */
const UP_THE_BEACH: Point[] = [
  [-0.12, 0.2, COVE.beach],
  [-0.08, 0.6, COVE.beach],
  [-0.35, 1.05, COVE.beach],
  [-1.2, 1.45, COVE.beach],
]
const UP_THE_COVE = UP_THE_BEACH.map((at) => walk(...at))

/** From the Cove's middle past the towels to the boardwalk in front of the hut's steps. */
const TO_THE_BOARDWALK = [...UP_THE_COVE.slice(0, 2), walk(0.35, 0.85, COVE.beach)]

/** Then up it onto the back of the round deck. */
const ONTO_THE_DECK = [...TO_THE_BOARDWALK, walk(0.85, 0.7, 0.05), walk(1.42, 0.02, COVE.deck)]

/**
 * Heights from blender/models/dock.py, to keep in step with it: snow the island's, pier DECK, picnicSeat TABLE_SEAT,
 * bench the bench model's 0.235 seat at BENCH_SCALE. Those of the boat are from blender/models/speedboat.py, over its
 * keel: boatSide GUNWALE, boatFloor FLOOR, and boatSeat that + CUSHION.
 */
const BOAT_KEEL = KEEL / BOAT_SIZE
const DOCK = {
  snow: 0,
  pier: 0.08,
  boatSide: BOAT_KEEL + 0.34,
  boatFloor: BOAT_KEEL + 0.225,
  boatSeat: BOAT_KEEL + 0.345,
  picnicSeat: 0.19,
  bench: 0.188,
}

/** From the Dock's middle onto the shore end of its pier. */
const UP_ONTO_PIER = [walk(-1.18, 0.15, DOCK.snow), walk(-1.18, -0.35, DOCK.pier)]

/** Then out along the planks over the sea. */
const ONTO_PIER = [...UP_ONTO_PIER, walk(-1.18, -1.865, DOCK.pier)]

/** Off the pier's edge, over the side of the speedboat beside it, and down onto its floor. */
const intoBoat = (x: number, y: number) => [
  walk(-1.8, y, DOCK.pier),
  walk(-1.95, y, DOCK.boatSide),
  walk(x, y, DOCK.boatFloor),
]

/** Where a penguin steps off the pier onto the tube on the water beside it, and where it sits then. */
const [OFF_PIER, ON_TUBE]: [Point, Point] = [
  [-0.8, -2.52, DOCK.pier],
  [TUBE_PLACE[0] / BOAT_SIZE, TUBE_PLACE[1] / BOAT_SIZE, seaAt("dock") + 0.02 / BOAT_SIZE],
]

/**
 * Heights from blender/models/dojoIsle.py, to keep in step with it: shore and foot the ends of the walkway (`deck`),
 * court COURT, garden the snow round its pond (TOP).
 */
const ISLE = { shore: 0.03, foot: 0.25, court: 1.03, garden: 1 }

/** Sitting on the stone before the Dojo and facing it, in a row at `y`, coming in behind that row. */
const meditating = (x: number, y: number): Visit => ({
  way: [walk(0, y - 0.35, ISLE.court), walk(x, y - 0.35, ISLE.court)],
  doing: [stayAt([x, y, ISLE.court], "sit", 40, [x, 3])],
})

/** Where the crowd on the Iceberg stands, in two rows along its front edge on the left. */
const TIPPING: Point[] = [
  [-2.55, -0.6, ICEBERG],
  [-2.2, -1.1, ICEBERG],
  [-1.7, -1.45, ICEBERG],
  [-1.15, -1.7, ICEBERG],
  [-0.55, -1.75, ICEBERG],
  [-1.85, -0.55, ICEBERG],
  [-1.35, -0.95, ICEBERG],
  [-0.8, -1.2, ICEBERG],
]

/** One of the crowd: it dances, now and then cheering the others on or catching its breath. */
const tipping = ([x, y, up]: Point, i: number): Visit => {
  const out: Point = [x * 1.6, -4]
  return {
    doing: [
      stayAt([x, y, up], "dance", 16 + 3 * i, out),
      stayAt([x, y, up], "wave", 2, out),
      stayAt([x, y, up], i % 3 === 0 ? "sit" : "stand", 4, out),
    ],
  }
}

export const SHORE: Plans = {
  // Sitting around the campfire, lying in the sun, surfing, sitting at the deck's table or on its edge, and standing by
  // the surfboards.
  cove: {
    headcount: [4, 8],
    ways: [
      {
        door: [-1.6, 3.5, COVE.path],
        via: [[-1.6, 2.9, COVE.path], [-1.6, 1.8, COVE.path], ...UP_THE_BEACH.toReversed()],
      },
    ],
    hub: [-0.3, -0.3, COVE.beach],
    visits: [
      {
        way: [...UP_THE_COVE, walk(-1.95, 1.15, COVE.beach), walk(-2.3, 0.75, COVE.beach)],
        doing: [stayAt([-2.12, 0.5, COVE.log], "sit", 30, [-1.4, 0.1])],
      },
      {
        way: [...UP_THE_COVE.slice(0, 3), walk(-0.62, 1.05, COVE.beach)],
        doing: [stayAt([-0.8, 0.76, COVE.log], "sit", 30, [-1.4, 0.1])],
      },
      {
        way: [walk(-0.8, -0.82, COVE.beach), walk(-1.35, -0.93, COVE.beach)],
        doing: [stayAt([-1.41, -0.57, COVE.log], "sit", 30, [-1.4, 0.1])],
      },
      { doing: [stayAt([0.05, 0, COVE.beach], "doze", 30, [0.05, -1])] },
      { doing: [stayAt([0.58, -0.02, COVE.beach], "sit", 25, [0.58, -1])] },
      {
        // Down the beach on a board and out over the waves, in and out again, then in on a wave and up the beach.
        way: [walk(-0.1, -0.5, COVE.beach)],
        doing: [
          stayAt([-0.1, -0.68, COVE.beach], "stand", 1, [-0.4, -2]),
          ...glide(
            [
              [-0.12, -1.16, -0.03],
              [-0.2, -1.32, -0.16],
              [-0.7, -1.9, COVE_SEA],
            ],
            "board",
            1,
            "surfboard",
          ),
          ...glide([[0.1, -2.1, COVE_SEA]], "board", 1.6, "surfboard"),
          ...glide([[-1.3, -2.4, COVE_SEA]], "board", 0.6, "surfboard"),
          ...glide([[0.05, -1.85, COVE_SEA]], "board", 1.6, "surfboard"),
          ...glide(
            [
              [-0.05, -1.52, COVE_SEA],
              [-0.08, -1.32, -0.16],
              [-0.1, -1.16, -0.03],
              [-0.1, -0.68, COVE.beach],
            ],
            "board",
            1,
            "surfboard",
          ),
        ],
      },
      {
        way: [...ONTO_THE_DECK, walk(1.5, -0.47, COVE.hop)],
        doing: [stayAt([1.5, -0.75, COVE.chair], "sit", 30, [2.7, -0.75])],
      },
      {
        way: [...ONTO_THE_DECK, walk(2.1, -0.15, COVE.deck), walk(2.6, -0.3, COVE.deck), walk(2.7, -0.47, COVE.hop)],
        doing: [stayAt([2.7, -0.75, COVE.chair], "sit", 30, [1.5, -0.75])],
      },
      {
        // On the edge of the deck, feet over the water.
        way: [...ONTO_THE_DECK, walk(1.08, -0.55, COVE.deck), walk(1.12, -1.3, COVE.deck), walk(1.8, -1.7, COVE.deck)],
        doing: [stayAt([1.8, -2.05, COVE.deck], "sit", 30, [1.8, -4])],
      },
      {
        // By the surfboards, looking out to sea.
        way: [...TO_THE_BOARDWALK, walk(0.9, 0.82, 0.05), walk(1.1, 1.15, COVE.beach)],
        doing: [stayAt([1.42, 1.5, COVE.beach], "stand", 12, [1.42, -2])],
      },
    ],
  },
  // Sitting on the end of the pier, going out in the speedboat and on the tube behind it, looking out over the water, and
  // resting on the shore.
  dock: {
    headcount: [4, 8],
    ways: [
      {
        door: [0.5, 3.5],
        via: [
          [0.5, 2.6, DOCK.snow],
          [0.5, 1.4, DOCK.snow],
        ],
      },
      {
        door: [3.5, 2.5],
        via: [
          [2.6, 2.65, DOCK.snow],
          [0.6, 2.6, DOCK.snow],
          [0.5, 1.4, DOCK.snow],
        ],
      },
    ],
    hub: [0.3, 0.5, DOCK.snow],
    visits: [
      { way: ONTO_PIER, doing: [stayAt([-1.25, -2.83, DOCK.pier], "sit", 30, [-1.25, -4])] },
      {
        way: [...UP_ONTO_PIER, walk(-1.18, -1.55, DOCK.pier)],
        doing: [
          stayAt([-0.85, -1.55, DOCK.pier], "stand", 8, [1, -1.55]),
          stayAt([-0.85, -1.55, DOCK.pier], "wave", 2, [1, -1.55]),
        ],
      },
      {
        way: [...ONTO_PIER, walk(-0.95, -2.08, DOCK.pier)],
        doing: [stayAt([-0.78, -2.08, DOCK.pier], "sit", 30, [1, -2.08])],
      },
      // At the wheel: the driver comes aboard in front of the front seats, and steps back onto the cushion.
      {
        way: [...ONTO_PIER, ...intoBoat(-2.45, -1.865)],
        doing: [withCompany(aboard(stayAt([-2.45, -2.07, DOCK.boatSeat], "steer", 70, [-2.45, 1]), "wheel"), 5)],
      },
      // On the cushions at the stern, by the gap behind the front seats.
      {
        way: [...ONTO_PIER, walk(-1.18, -2.485, DOCK.pier), ...intoBoat(-2.28, -2.485)],
        doing: [aboard(stayAt([-2.28, -2.695, DOCK.boatSeat], "sit", 30, [-2.28, 1]), "stern")],
      },
      // On the tube that the boat pulls, facing where its rope is tied.
      {
        way: [...ONTO_PIER, walk(-1.18, -2.52, DOCK.pier), walk(...OFF_PIER)],
        doing: [
          ...hopTo(OFF_PIER, ON_TUBE),
          withCompany(
            aboard(stayAt(ON_TUBE, "tow", 70, [BERTH[0] / BOAT_SIZE, (BERTH[1] - HITCH) / BOAT_SIZE]), "tube"),
            3,
          ),
          ...hopTo(ON_TUBE, OFF_PIER, 0.3),
        ],
      },
      { way: [walk(1.3, 0.5, DOCK.snow)], doing: [stayAt([1.3, 0.92, DOCK.picnicSeat], "sit", 30, [1.3, 2])] },
      {
        way: [walk(0.55, 0.6, DOCK.snow), walk(0.55, 2.15, DOCK.snow), walk(1.7, 2.15, DOCK.snow)],
        doing: [stayAt([1.7, 1.68, DOCK.picnicSeat], "sit", 30, [1.7, 0])],
      },
      {
        way: [walk(-0.3, 1.45, DOCK.snow), walk(-1.7, 1.45, DOCK.snow)],
        doing: [stayAt([-2.07, 1.45, DOCK.bench], "sit", 30, [0, 1.45])],
      },
      {
        way: [walk(-0.05, 0.1, DOCK.snow)],
        doing: [
          stayAt([-0.15, -0.55, DOCK.snow], "stand", 6, [-0.15, -2]),
          stayAt([-0.15, -0.55, DOCK.snow], "wave", 2, [-0.15, -2]),
        ],
      },
    ],
  },
  // Over the walkway and up the steps to sit in rows before the Dojo, stand at its door, or look at the water.
  dojoIsle: {
    headcount: [3, 6],
    ways: [
      {
        door: [0, -6.7],
        via: [
          [0, -5, ISLE.shore],
          [0, -2.4, ISLE.foot],
          [0, -1.3, ISLE.court],
        ],
      },
    ],
    hub: [0, -0.9, ISLE.court],
    visits: [
      meditating(-0.5, 0.85),
      meditating(0.5, 0.85),
      meditating(-1.05, 0.85),
      meditating(1.05, 0.85),
      meditating(-0.78, 0.15),
      meditating(0.78, 0.15),
      { doing: [stayAt([0, 1.6, ISLE.court], "stand", 12, [0, 3])] },
      {
        // Past the end of the garden's low edge, to the pond.
        way: [walk(-1, -0.8, ISLE.court), walk(-1.75, -0.8, ISLE.garden)],
        doing: [stayAt([-2.2, -0.78, ISLE.garden], "stand", 15, [-2.35, 0.4])],
      },
      {
        // Where a stone of the walkway's edge is gone.
        way: [walk(0, -1.3, ISLE.court), walk(0, -2.4, ISLE.foot), walk(0, -4.1, 0.11)],
        doing: [stayAt([0.5, -4.12, 0.11], "stand", 15, [3, -4.12])],
      },
    ],
  },
  // Out in the sea, so the penguins there stay: a crowd that dances at one edge, as everyone did to tip the iceberg over.
  iceberg: { ways: [], hub: [0, 0], visits: TIPPING.map(tipping) },
}
