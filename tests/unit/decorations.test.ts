import { existsSync } from "node:fs"
import { afterEach, expect, test, vi } from "vitest"
import { loadRoom } from "../../src/render/assets"
import { THING_TYPES } from "../../src/sim/catalog"
import { type RoomName, ROOMS } from "../../src/sim/rooms"
import { edgePointsOf, loadFromDisk } from "./glb"
import {
  type At,
  alongTheWay,
  atTheMiddle,
  hangoutsByEveryWay,
  inTheWay,
  named,
  pathOf,
  shown,
  standingPoints,
  STEP,
  stretchesIn,
} from "./walks"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false })) // which reads the page's address
afterEach(() => void vi.restoreAllMocks())

// Christmas decorations go round the places penguins use: never where one walks, stands or sits.

/** A room's rugs and trim, up to this high, aren't furniture that penguins already walk through. */
const RUG = 0.05
/** A decoration this near furniture that penguins already walk through, in tiles, adds nothing to it. */
const BESIDE = 0.2

const PLACES = THING_TYPES.filter((type) => existsSync(`src/models/holiday/${type}.glb`))

test.each(PLACES)("penguins at the %s never walk into its Christmas decorations", (type) => {
  const surface = standingPoints(type, `holiday/${type}`)
  for (const hangout of hangoutsByEveryWay(atTheMiddle(type))) {
    const path = pathOf(hangout)
    for (const [i, a] of path.slice(0, -1).entries()) {
      const b = path[i + 1]!
      if (a.stay?.lift) continue
      expect(inTheWay(surface, a, b), `${type}: (${a.x}, ${a.y}, ${a.z}) to (${b.x}, ${b.y}, ${b.z})`).toEqual([])
    }
  }
})

const ROOMS_DECORATED = (Object.keys(ROOMS) as RoomName[]).filter((room) =>
  existsSync(`src/models/holiday/rooms/${room}.glb`),
)

test.each(ROOMS_DECORATED)("penguins in the %s never walk or stand in its Christmas decorations", async (room) => {
  loadFromDisk()
  const { plan } = await loadRoom(room)
  const surface = edgePointsOf(`holiday/rooms/${room}`, STEP)
  // Penguins walk these straight lines even where the room's own furniture stands, such as a counter before a till or
  // the seat they are going to. A decoration right beside such furniture adds nothing to that, so it is let off.
  const furniture = edgePointsOf(`rooms/${room}`, STEP)
  const added = (a: At, b: At) => {
    const hit = alongTheWay(surface, a, b)
    const already = hit.length > 0 ? alongTheWay(furniture, a, b, RUG) : []
    return hit.filter(([x, , z]) => !already.some(([fx, , fz]) => Math.hypot(x - fx, z - fz) < BESIDE))
  }
  const blocked = [
    ...plan.spots.map((spot) => ({ way: `at ${spot.activity}`, at: inTheWay(surface, spot, spot) })),
    ...stretchesIn(plan).map(([a, b]) => ({ way: named([a, b]), at: shown(added(a, b)) })),
  ].filter(({ at }) => at.length > 0)
  expect(blocked).toEqual([])
})
