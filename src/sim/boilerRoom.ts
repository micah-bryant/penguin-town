import { currentStep, type Rest, type Walker } from "./cast"
import { RUMMAGE, STOKING } from "./pose"
import type { Activity } from "./rooms"

// What goes on in the Boiler Room by the clock. One shovels coal into the fire until the boiler is too hot, and the other one,
// who watches the gauge, waves and turns a valve until it has cooled down. Others look for old papers in the cabinets.

const { load, loads, every, round, rounds, waves, waved, turns, turned, claps, ends } = STOKING
/** How often whoever minds the gauge looks at the other one, or round for somebody while alone, and for how long. */
const LOOKS = { every: 6, lasts: 2 }

const at = (all: Iterable<Walker>, activity: Activity) =>
  [...all].find(({ rest, outing }) => rest && outing!.hangout.key.startsWith(`${activity} `))

/** For how long the two have been at the boiler together, or undefined. It is less than 0 while a load from before that ends. */
export function firedFor(all: Iterable<Walker>, clock: number): number | undefined {
  const [stoker, minder] = [at(all, "stoke"), at(all, "gauge")]
  return stoker && minder && clock - currentStep(stoker)!.stay!.offset!
}

/** Says what the two at the boiler do, and `knows` whose first load the other one has waited for. */
export function mindBoiler(clock: number, spots: ReadonlyMap<Walker, { heading: number }>, knows: WeakSet<Rest>) {
  const [stoker, minder] = [at(spots.keys(), "stoke"), at(spots.keys(), "gauge")]
  if (stoker) stoker.heading = spots.get(stoker)!.heading
  if (minder) minder.heading = spots.get(minder)!.heading
  if (stoker && minder) {
    const stays = [stoker, minder].map((walker) => currentStep(walker)!.stay!)
    if (!knows.has(stoker.rest!)) {
      knows.add(stoker.rest!)
      const alone = (stoker.rest!.time - clock + stays[0]!.offset!) % every
      const wait = alone > load && alone < 2 * load ? 2 * load - alone : 0
      for (const stay of stays) stay.offset! += wait
      for (const { rest } of [stoker, minder]) rest!.seconds += wait
    }
    const time = clock - stays[0]!.offset!
    const t = time < rounds * round ? time % round : round
    const toMinder = Math.atan2(minder.toX - stoker.toX, minder.toZ - stoker.toZ)
    stoker.rest!.pose = t < loads * load ? "stoke" : t > claps && t < ends ? "applaud" : "stand"
    if (t > waves && t < ends) stoker.heading = toMinder
    minder.rest!.pose = t > waves && t < waved ? "wave" : t > turns && t < turned ? "decorate" : "stand"
    const isLooking = t < waves && (t + LOOKS.every) % LOOKS.every > LOOKS.every - LOOKS.lasts
    if (isLooking || (t > waves && t < waved)) minder.heading = toMinder + Math.PI
  } else if (stoker && !knows.has(stoker.rest!)) {
    // Alone, it throws in a load now and then, and doesn't leave in the middle of one.
    const { rest } = stoker
    const alone = rest!.time % every
    if (alone < load || alone > 2 * load) return
    rest!.pose = "stoke"
    rest!.seconds = Math.max(rest!.seconds, rest!.time + 2 * load - alone)
  } else if (minder && minder.rest!.time % LOOKS.every > LOOKS.every - LOOKS.lasts) minder.rest!.pose = "peek"
}

/** Has those at the cabinets stand there with a paper once they have found one. */
export function findPapers(spots: Iterable<Walker>) {
  for (const { rest, outing } of spots)
    if (rest && rest.time > RUMMAGE.finds && outing!.hangout.key.startsWith("rummage ")) rest.pose = "stand"
}

/** Where the paper is that somebody finds, seen from where it stands before the drawer. */
export const IN_DRAWER = { ahead: 0.61, up: 0.6 }
