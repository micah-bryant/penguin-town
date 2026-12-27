import type { Point3, Step } from "./plan"

// The way up a rope ladder on a ship, such as to the crow's nest: from the deck onto the rail, round the outermost rope to the outside of
// the ladder, up that, and over the edge of what is at its top.

/** Where one steps up to it on the deck, on the rail, on the lowest rungs, at the topmost, before the edge of the place that it leads to,
 * and that place. */
export type Rigging = Point3[]

/** How fast penguins climb it, and how fast they hop on and off. */
const SPEED = { climb: 0.55, hop: 1.6 }

/** Along a rope ladder that leans, one tile long. */
function along(foot: Point3, top: Point3): Point3 {
  const [x, y, z] = [top.x - foot.x, top.y - foot.y, top.z - foot.z]
  const long = Math.hypot(x, y, z)
  return { x: x / long, y: y / long, z: z / long }
}

const hop = (from: Point3, to: Point3, high: number, normal?: Point3): Step[] => [
  {
    x: (from.x + to.x) / 2,
    y: Math.max(from.y, to.y) + high,
    z: (from.z + to.z) / 2,
    gait: "hop",
    speed: SPEED.hop,
  },
  { ...to, normal, gait: "hop", speed: SPEED.hop },
]

const climb = (to: Point3, normal?: Point3): Step => ({ ...to, normal, gait: "climb", speed: SPEED.climb })

/** From the deck up to the place at the top. */
export function goAloft([deck, rail, foot, top, edge, nest]: Rigging): Step[] {
  const normal = along(foot!, top!)
  const climbs = [climb(top!, normal), climb(edge!)]
  return [...hop(deck!, rail!, 0.1), ...hop(rail!, foot!, 0.1, normal), ...climbs, ...hop(edge!, nest!, 0.1)]
}

/** And down again, still facing the mast. */
export function comeDown([deck, rail, foot, top, edge, nest]: Rigging): Step[] {
  const normal = along(foot!, top!)
  const backward = [...hop(nest!, edge!, 0.1), climb(top!, normal), climb(foot!, normal)]
  for (const step of backward) step.isBackward = true
  return [...backward, ...hop(foot!, rail!, 0.1), ...hop(rail!, deck!, 0.1)]
}
