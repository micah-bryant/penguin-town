import type { Walker } from "./cast"
import type { Point3 } from "./plan"
import { between, HOOPS, TURNS, turnOf } from "./pose"
import type { Activity } from "./rooms"

// Two in the Sport Shop who take turns at the hoop, with one ball, which goes from the floor between them into the first one's
// flippers, and from each throw to the other one.

/** The middle of the hoop, and how far to either side of it and where those stand who throw, as in
 * blender/rooms/sportShop.py, enlarged. */
export const HOOP = { x: 0, y: 2.32, z: -3.02 }
const LINE = { x: 0.42, z: -0.96 }
/** Half the size of the ball. */
export const BASKETBALL = 0.1
/** How far before the middle of the hoop a throw that misses hits its rim, and how much higher. */
const RIM = { ahead: 0.22, up: 0.13 }
/** Where the ball is held, and from where it is thrown. */
const [HELD, OVERHEAD] = [
  { ahead: 0.27, up: 0.25 },
  { ahead: 0.1, up: 0.68 },
]
/** How fast it falls, in tiles a second each second. It is slow, to be seen well. */
const GRAVITY = 7

const mix = (a: Point3, b: Point3, share: number): Point3 => ({
  x: a.x + (b.x - a.x) * share,
  y: a.y + (b.y - a.y) * share,
  z: a.z + (b.z - a.z) * share,
})

/** Where whoever stands to one side, -1 or 1, faces: from the other one at 0 to the hoop at 1. */
function facing(side: number, share: number): number {
  const other = (-side * Math.PI) / 2
  return other + (Math.atan2(-side * LINE.x, HOOP.z - LINE.z) - other) * share
}

const before = (side: number, heading: number, ahead: number, up: number): Point3 => ({
  x: side * LINE.x + Math.sin(heading) * ahead,
  y: up,
  z: LINE.z + Math.cos(heading) * ahead,
})

/** Where the ball lies while nobody plays. */
export const ON_THE_FLOOR: Point3 = { x: 0, y: BASKETBALL, z: LINE.z }

/** Where the ball is after so many seconds of a game. The one who began stands to one side, -1 or 1. */
export function basketballAt(time: number, began: number): Point3 {
  const { k, t, isMiss, isOver } = turnOf(HOOPS, time)
  if (isOver) return ON_THE_FLOOR
  const side = k % 2 ? -began : began
  const { picks, dribbles, raises, throws, hits } = HOOPS
  if (t < throws) {
    const turned = k === 0 ? between(t, picks, dribbles) : 1
    const held = before(side, facing(side, turned), HELD.ahead, HELD.up)
    if (turned < 1) {
      const far = LINE.x + (HELD.ahead - LINE.x) * turned
      return before(side, facing(side, turned), far, BASKETBALL + (HELD.up - BASKETBALL) * turned)
    }
    if (t > dribbles && t < raises)
      held.y += (Math.abs(Math.cos((t - dribbles) * Math.PI * 2)) - 1) * (HELD.up - BASKETBALL)
    return mix(held, before(side, facing(side, 1), OVERHEAD.ahead, OVERHEAD.up), between(t, raises, throws - 0.1))
  }
  // Each leap ends where the next one begins.
  const isLast = k === HOOPS.turns - 1
  const caught = isLast ? ON_THE_FLOOR : before(-side, facing(-side, 1), HELD.ahead, HELD.up)
  const floor = (share: number): Point3 => ({ ...mix(HOOP, caught, share), y: BASKETBALL })
  const leaps: [to: Point3, seconds: number][] = isMiss
    ? [
        [{ x: 0, y: HOOP.y + RIM.up, z: HOOP.z + RIM.ahead }, hits - throws],
        [floor(0.45), 1],
        [floor(0.78), 0.6],
        [caught, 0.5],
      ]
    : [
        [HOOP, hits - throws],
        [floor(0), 0.8],
        [floor(0.55), 0.75],
        [caught, 0.55],
      ]
  let from = before(side, facing(side, 1), OVERHEAD.ahead, OVERHEAD.up)
  let left = t - throws
  for (const [to, seconds] of leaps) {
    if (left < seconds) {
      const at = mix(from, to, left / seconds)
      return { ...at, y: at.y + (GRAVITY / 2) * left * (seconds - left) }
    }
    left -= seconds
    from = to
  }
  // The last time it comes to rest with one more little hop.
  return isLast && left < 0.25 ? { ...from, y: from.y + (GRAVITY / 2) * left * (0.25 - left) } : from
}

/** The two who play, or none: for how long already, and to which side whoever began stands. */
export function gameOf(players: readonly Walker[], clock: number): { time: number; began: number } | undefined {
  const player = players.find(({ rest }) => rest?.pose === "hoops")
  if (!player) return undefined
  const time = clock - player.outing!.hangout.steps[player.outing!.step]!.stay!.offset!
  return { time, began: Math.sign(player.toX) * (time < TURNS.hoops ? 1 : -1) }
}

/** Has the two turn to the hoop, and to each other. */
export function shootHoops(clock: number, spots: ReadonlyMap<Walker, { activity: Activity }>) {
  const players = [...spots].flatMap(([walker, { activity }]) => (activity === "hoops" ? [walker] : []))
  for (const player of players) {
    const game = gameOf([player], clock)
    if (!game) continue
    const { k, t, isOwn, isOver } = turnOf(HOOPS, game.time)
    const { picks, dribbles, throws } = HOOPS
    const toHoop =
      isOver || (isOwn && k > 0)
        ? 1
        : isOwn
          ? between(t, picks, dribbles)
          : between(t, throws, throws + 0.5) + (k > 0 ? 1 - between(t, 0, 0.6) : 0)
    player.heading = facing(Math.sign(player.toX), toHoop)
  }
}
