import { currentStep, type Rest, type Walker } from "./cast"
import type { Costume, Point3 } from "./plan"
import type { Pose } from "./pose"
import type { Activity } from "./rooms"

// The fashion show at the Gift Shop: one model after another comes out through the curtain, walks down the runway to the star,
// shows what it wears, and goes back to change.

/** When a model is on the star, turns around there, bows and is back behind the curtain, in seconds from when it set out. */
export const TURN = { arrives: 3.6, poses: 6, bows: 7.5, leaves: 9.7, isBack: 13.3, ends: 13.5 }
/** How far behind the star the models wait, and how much lower the runway is than the star, before the room is enlarged. */
const [BACKSTAGE, LOWER] = [2.35, 0.04]
/** Farther away than this, seen as a share of the whole way, it is behind the wall, and isn't drawn. */
const HIDDEN = 0.85
/** How long the pose of bowing goes on before the bow begins. */
const BEFORE_BOW = 0.6
/** The first of them waves from the star when the room opens. */
const HEAD_START = TURN.poses + 0.4
/** What they wear, one after the other. There are more than models, so that each has something else on each time. */
export const OUTFITS = ["dandy", "party", "diva", "royal", "movie"] as const satisfies Costume[]

/** How far from the star one of so many models is, 0 to 1, what it does there and for how long already, and what it wears. */
export function modelAt(i: number, of: number, clock: number) {
  const since = clock + HEAD_START - i * TURN.ends
  const round = Math.floor(since / (of * TURN.ends))
  const t = since - round * of * TURN.ends
  const wears = OUTFITS[(((round * of + i) % OUTFITS.length) + OUTFITS.length) % OUTFITS.length]!
  const isGoing = t >= TURN.leaves
  const away = t < TURN.arrives ? 1 - t / TURN.arrives : isGoing ? (t - TURN.leaves) / (TURN.isBack - TURN.leaves) : 0
  let pose: Pose = away > 0 && away < 1 ? "walk" : "stand"
  let time = t
  if (t >= TURN.arrives && !isGoing) {
    pose = t < TURN.poses ? "twirl" : t < TURN.bows ? "wave" : "bow"
    time -= pose === "twirl" ? TURN.arrives : pose === "wave" ? TURN.poses : TURN.bows - BEFORE_BOW
  }
  return { away: Math.min(1, away), pose, time, isGoing, wears }
}

/**
 * Has the models walk, the others watch, and the hairdresser dry the hair of whoever sits in the chair before it.
 */
export function show(clock: number, spots: ReadonlyMap<Walker, Point3 & { activity: Activity; scale: number }>) {
  const models = [...spots].filter(([, { activity }]) => activity === "model")
  let isClapping = false
  for (const [i, [walker, star]] of models.entries()) {
    const { away, pose, time, isGoing, wears } = modelAt(i, models.length, clock)
    walker.fromZ = walker.toZ = star.z - away * BACKSTAGE * star.scale
    walker.fromY = walker.toY = star.y - Math.min(1, away * 4) * LOWER * star.scale
    walker.heading = isGoing ? Math.PI : 0
    walker.rest!.pose = pose
    Object.assign(currentStep(walker)!.stay!, { offset: clock - time, hidden: away > HIDDEN || undefined })
    walker.outing!.hangout.wears = wears
    isClapping ||= pose === "wave" || pose === "bow"
  }
  const isBusy = [...spots].some(([{ rest }, { activity }]) => activity === "salon" && rest)
  for (const [{ rest }, { activity }] of spots) {
    if (activity === "watch") setPose(rest, isClapping ? "clap" : "sit")
    if (activity === "style") setPose(rest, isBusy ? "style" : "stand")
  }
}

function setPose(rest: Rest | undefined, pose: Pose) {
  if (rest) rest.pose = pose
}
