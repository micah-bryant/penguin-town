import { currentStep, type Rest, type Walker } from "./cast"
import type { Pose } from "./pose"
import type { Activity } from "./rooms"

/** When each part of a lesson begins, and when all of it is over, in seconds. */
export const LESSON = {
  explains: 0,
  asks: 16,
  listens: 22,
  praises: 29,
  writes: 33,
  plane: 37,
  innocent: 43,
  ends: 45,
}

/** Where paper planes come down: the waste basket beside the School's teacher, at its rim, as in blender/rooms/school.py. */
export const PAPER_BASKET = { x: -1.55, y: 0.36, z: -3.07 }

/**
 * Has a class go on with its lesson: the teacher explains something and asks a question, for which the pupils raise a
 * flipper. One of them answers, all clap, and then the teacher writes on the board, with its back to whoever throws a
 * paper plane, if any fly there. Pupils leave between two lessons; `knowsWhen` holds the stays that have been told when.
 */
export function teach(
  clock: number,
  spots: ReadonlyMap<Walker, { activity: Activity }>,
  knowsWhen: WeakSet<Rest>,
  hasPlanes: boolean,
) {
  const now = clock % LESSON.ends
  /** Those who have been there since the question at least, so that they stay the same when others come. */
  const asked: Walker[] = []
  for (const [walker, { activity }] of spots) {
    const { rest } = walker
    if (activity === "teach" && rest) rest.pose = teaching(now)
    if (activity !== "study" || !rest) continue
    if (rest.time >= now - LESSON.listens) asked.push(walker)
    rest.pose = learning(now)
    if (knowsWhen.has(rest)) continue
    knowsWhen.add(rest)
    const lessons = now < LESSON.praises && Math.random() < 0.6 ? 2 : 3
    rest.seconds = rest.time + lessons * LESSON.ends - now + Math.random() * 6
  }
  if (asked.length === 0) return
  // They take turns, as far as the class stays the same.
  const count = Math.floor(clock / LESSON.ends)
  if (now >= LESSON.listens && now < LESSON.praises) asked[count % asked.length]!.rest!.pose = "answer"
  if (!hasPlanes || now < LESSON.plane || now >= LESSON.innocent) return
  const thrower = asked[(count + 1) % asked.length]!
  thrower.rest!.pose = "plane"
  currentStep(thrower)!.stay!.offset = clock - now + LESSON.plane
}

const teaching = (now: number): Pose =>
  now < LESSON.asks ? "lecture" : now < LESSON.praises ? "ask" : now < LESSON.writes ? "lecture" : "chalk"

function learning(now: number): Pose {
  if (now < LESSON.asks || now >= LESSON.writes) return "write"
  if (now < LESSON.listens) return "raise"
  return now < LESSON.praises ? "sit" : "clap"
}
