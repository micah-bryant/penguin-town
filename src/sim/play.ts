import type { Rest, Walker } from "./cast"
import type { Point3 } from "./plan"
import type { Pose } from "./pose"
import type { Activity } from "./rooms"

// The play at the Theater: two friends walk through the snow, a snowman sneaks up on them and stands still whenever one of
// them looks round, until it makes them jump, and in the end all three dance.

/** When each part of the play begins, and when all of it is over, in seconds. */
export const PLAY = {
  opens: 0,
  walks: 4,
  sneaks: 14,
  scares: 32,
  dances: 37.5,
  bows: 54,
  closes: 61,
  rests: 64,
  ends: 72,
}
/** It is well under way when the room opens. */
const HEAD_START = PLAY.dances + 2
/** How long the curtain takes. */
const DRAWN_IN = 3

/** To the front, to the right and to the left, as seen from the seats. */
const [FRONT, RIGHT, LEFT] = [0, Math.PI / 2, -Math.PI / 2]

/**
 * From when on an actor is where on the stage, so far to the right of its middle, and what it does there until the next
 * entry, where it gets to by then. It looks the way it goes, unless it says otherwise.
 */
type Cue = [from: number, x: number, pose: Pose, heading?: number]

const PARTS: Record<"first" | "second" | "snowman", Cue[]> = {
  first: [
    [PLAY.opens, -2.9, "stand"],
    [PLAY.walks, -2.9, "walk"],
    [9, 0.3, "talk", FRONT],
    [PLAY.sneaks, 0.3, "stand", FRONT],
    [17.6, 0.3, "stand", RIGHT],
    [19.4, 0.3, "stand", FRONT],
    [23.6, 0.3, "stand", RIGHT],
    [25.4, 0.3, "stand", FRONT],
    [29.6, 0.3, "stand", RIGHT],
    [31.2, 0.3, "stand", FRONT],
    [PLAY.scares, 0.3, "rejoice", RIGHT],
    [33, 0.3, "walk"],
    [34.4, -1.1, "stand", RIGHT],
    [36, -1.1, "walk"],
    [PLAY.dances, 0, "dance", FRONT],
    [PLAY.bows, 0, "bow", FRONT],
    [PLAY.closes, 0, "stand", FRONT],
    [66.5, 0, "walk"],
    [71, -2.9, "stand", RIGHT],
  ],
  second: [
    [PLAY.opens, -3.2, "stand"],
    [5, -3.2, "walk"],
    [10, -0.35, "wave", FRONT],
    [PLAY.sneaks, -0.35, "talk", FRONT],
    [PLAY.scares, -0.35, "rejoice", RIGHT],
    [32.8, -0.35, "walk"],
    [34.2, -1.75, "stand", RIGHT],
    [36, -1.75, "walk"],
    [PLAY.dances, -1, "dance", FRONT],
    [PLAY.bows, -1, "bow", FRONT],
    [PLAY.closes, -1, "stand", FRONT],
    [65.5, -1, "walk"],
    [69, -3.2, "stand", RIGHT],
  ],
  snowman: [
    [PLAY.opens, 2.35, "stand", FRONT],
    [PLAY.sneaks, 2.35, "sneak", LEFT],
    [17.2, 1.7, "stand", LEFT],
    [20, 1.7, "sneak", LEFT],
    [23.2, 1.25, "stand", LEFT],
    [26, 1.25, "sneak", LEFT],
    [29.2, 0.85, "stand", LEFT],
    [PLAY.scares, 0.85, "rejoice", LEFT],
    [34.5, 0.85, "wave", LEFT],
    [36, 0.85, "walk"],
    [PLAY.dances, 1, "dance", FRONT],
    [PLAY.bows, 1, "bow", FRONT],
    [PLAY.closes, 1, "stand", FRONT],
    [66, 1, "walk"],
    [69, 2.35, "stand", FRONT],
  ],
}
type Part = keyof typeof PARTS

const nowAt = (clock: number) => (clock + HEAD_START) % PLAY.ends

/** How far the play is after so many seconds in the room, and how many there were before it. */
export const playAt = (clock: number) => ({
  now: nowAt(clock),
  before: Math.floor((clock + HEAD_START) / PLAY.ends),
})

/** Where an actor is on the stage so far into the play, and what it does. */
export function actorAt(part: Part, now: number): { x: number; pose: Pose; heading: number } {
  const cues = PARTS[part]
  const i = cues.findLastIndex(([from]) => from <= now)
  const [from, x, pose, heading] = cues[i]!
  const [until, toX] = cues[i + 1] ?? [PLAY.ends, x]
  const way = toX === x ? FRONT : toX > x ? RIGHT : LEFT
  return { x: x + ((toX - x) * (now - from)) / (until - from), pose, heading: heading ?? way }
}

/** How far the curtain is open after so many seconds in the room, 0 to 1. */
export function curtainAt(clock: number): number {
  const now = nowAt(clock)
  const share = now < PLAY.closes ? now / DRAWN_IN : 1 - (now - PLAY.closes) / DRAWN_IN
  return Math.min(1, Math.max(0, share))
}

function watching(now: number): Pose {
  if (now >= PLAY.scares && now < PLAY.dances - 2) return "gasp"
  return now >= PLAY.bows && now < PLAY.rests ? "clap" : "sit"
}

/** The music stops whenever the snowman stands still, and goes on as it sneaks up again. */
function playing(now: number): Pose {
  if (now >= PLAY.bows && now < PLAY.closes) return "clap"
  return now < PLAY.closes && actorAt("snowman", now).pose === "stand" && now > PLAY.sneaks ? "sit" : "piano"
}

/**
 * Has the actors play and the others watch. Whoever sits down stays until the curtain has closed, and half of them for
 * the next play too, so that they don't all leave at once; `knowsWhen` holds the stays that have been told when.
 */
export function play(
  clock: number,
  spots: ReadonlyMap<Walker, Point3 & { activity: Activity; scale: number }>,
  knowsWhen: WeakSet<Rest>,
) {
  const now = nowAt(clock)
  const actors = [...spots].filter(([, { activity }]) => activity === "act" || activity === "snowman")
  const middle = actors[0]?.[1]
  for (const [i, [walker, { activity, scale }]] of actors.entries()) {
    const { x, pose, heading } = actorAt(activity === "snowman" ? "snowman" : i === 0 ? "first" : "second", now)
    walker.fromX = walker.toX = middle!.x + x * scale
    walker.heading = heading
    walker.rest!.pose = pose
  }
  for (const [{ rest }, { activity }] of spots) {
    if (activity === "pianist") rest!.pose = playing(now)
    if (activity !== "watch" || !rest) continue
    rest.pose = watching(now)
    if (knowsWhen.has(rest)) continue
    knowsWhen.add(rest)
    const plays = (now < PLAY.scares ? 1 : 2) + Math.round(Math.random())
    rest.seconds = rest.time + plays * PLAY.ends - now - (PLAY.ends - PLAY.rests) + Math.random() * 5
  }
}
