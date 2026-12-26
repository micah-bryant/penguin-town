import { currentStep, type Rest, type Walker } from "./cast"
import type { Point3 } from "./plan"
import { between, type Pose, SURFING } from "./pose"
import type { Activity } from "./rooms"

// The surfing lesson at the Surf Shop: all lie down on their boards on the sand and paddle, jump up and ride, in step with
// whoever shows them how. Each time another one falls off, and the others laugh.

/** How far into a lesson the room opens: all ride with their flippers out. */
const HEAD_START = 16.4
/** How high they jump, how far beside its board one lands, to its left, how much higher than the sand a board is, enlarged, and how
 * far back they lie down to be on the middle of it. */
const [JUMP, BESIDE, ON_BOARD, LIES_BACK] = [0.22, 0.38, 0.062, 0.2]
/** The moment of a laugh when they start to, in the pose for that, in which it lasts for four seconds. */
const FUN = 7.5

/** What somebody does at a moment of the lesson, and since when. */
function doing(t: number, isFalling: boolean, isCoach: boolean): [Pose, number] {
  const { paddles, jumps, rides, wobbles, falls, lies, shakes, climbs, back } = SURFING
  if (t < paddles) return [isCoach ? "lecture" : "stand", 0]
  if (t < jumps) return ["belly", paddles]
  if (t < rides) return ["hop", jumps]
  if (t < wobbles) return ["board", rides]
  if (t < falls) return ["balance", wobbles]
  if (isFalling) {
    if (t < lies) return ["hop", falls]
    if (t < shakes) return ["nap", lies]
    if (t < climbs) return ["shiver", shakes]
    return [t < back ? "hop" : "stand", climbs]
  }
  if (t < lies) return ["balance", wobbles]
  return t < shakes + 1 && !isCoach ? ["laugh", lies - FUN] : ["applaud", lies]
}

/** The same for whoever is too late to join in. */
const watching = (t: number): [Pose, number] => [t < SURFING.lies ? "stand" : "applaud", SURFING.lies]

const share = (t: number, from: number, to: number) => Math.min(1, Math.max(0, (t - from) / (to - from)))

/** How far off its board, 0 to 1, whoever falls is, how high up in the air anybody is, and how far back on the board. */
export function leaping(t: number, isFalling: boolean) {
  const { paddles, jumps, rides, falls, lies, climbs, back } = SURFING
  const hop = (from: number, to: number) => Math.sin(share(t, from, to) * Math.PI)
  const off = isFalling ? share(t, falls, lies) - share(t, climbs, back) : 0
  const behind = (between(t, paddles, paddles + 0.4) - between(t, jumps, rides)) * LIES_BACK
  return { off, behind, up: (hop(jumps, rides) + (isFalling ? hop(falls, lies) + hop(climbs, back) : 0)) * JUMP }
}

/** Has the lesson go on. Pupils leave between two of them, for which `knowsWhen` holds the stays that have been told when. */
export function surf(
  clock: number,
  spots: ReadonlyMap<Walker, Point3 & { activity: Activity; heading: number }>,
  knowsWhen: WeakSet<Rest>,
) {
  const { ends } = SURFING
  const since = clock + HEAD_START
  const t = since % ends
  const all = [...spots].filter(([{ rest }, { activity }]) => rest && (activity === "surf" || activity === "coach"))
  const pupils = all.filter(([, { activity }]) => activity === "surf")
  // Whoever comes later stands on its board and watches until the next lesson.
  const able = pupils.filter(([{ rest }]) => rest!.time >= Math.min(t - SURFING.paddles, clock))
  const falling = able[Math.floor(since / ends) % Math.max(1, able.length)]?.[0]
  for (const [walker, spot] of all) {
    const rest = walker.rest!
    const isFalling = walker === falling
    const isLate = spot.activity === "surf" && !able.some(([each]) => each === walker)
    const [pose, from] = isLate ? watching(t) : doing(t, isFalling, spot.activity === "coach")
    const { off, behind, up } = leaping(isLate ? 0 : t, isFalling)
    const [sin, cos] = [Math.sin(spot.heading), Math.cos(spot.heading)]
    const x = spot.x + cos * off * BESIDE - sin * behind
    const z = spot.z - sin * off * BESIDE - cos * behind
    const y = spot.y - off * ON_BOARD + up
    Object.assign(walker, { fromX: x, toX: x, fromY: y, toY: y, fromZ: z, toZ: z })
    rest.pose = pose
    currentStep(walker)!.stay!.offset = clock - t + from
    if (spot.activity === "coach" || knowsWhen.has(rest)) continue
    knowsWhen.add(rest)
    const lessons = t < SURFING.paddles && Math.random() < 0.5 ? 1 : 2
    rest.seconds = rest.time + lessons * ends - t + Math.random() * 3
  }
}
