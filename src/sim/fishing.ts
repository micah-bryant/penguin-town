import { currentStep, type Walker } from "./cast"
import type { Point3 } from "./plan"
import type { Activity } from "./rooms"

// Whoever fishes behind the Ski Lodge: it comes in with what it has caught, holds that up, and goes out again for more.

/** How long it walks from outside to where it stops, holds up its fish, and is seen and out there in all, in seconds. */
const CATCH = { walks: 1.3, shows: 8, ends: 42 }
/** How far behind where it stops it sets out, and from how far on the wall hides it, before the room is enlarged. */
const [OUTSIDE, HIDDEN] = [0.95, 0.86]
/** The first fish is up when the room opens. */
const HEAD_START = CATCH.walks + 1
/** How long the door takes to open or close. */
const SWINGS = 0.45
/** How long it turns around for before it goes, in seconds. Its fish goes round with it. */
const TURNS_ROUND = 0.6
const FISH = [0xf08a35, 0x4f9fd8, 0xe0607a, 0x7fb84a]

const clamp = (share: number) => Math.min(1, Math.max(0, share))
const sinceItSetOut = (clock: number) => (clock + HEAD_START) % CATCH.ends

/** How far the door is open, 0 to 1. */
export function doorAt(clock: number): number {
  const t = sinceItSetOut(clock)
  const goes = CATCH.walks + CATCH.shows
  const open = (from: number, to: number) => clamp(Math.min(t - from, to - t) / SWINGS)
  const isNext = clamp((t - CATCH.ends) / SWINGS + 1)
  return Math.max(isNext, open(-SWINGS, CATCH.walks + SWINGS), open(goes - SWINGS, goes + CATCH.walks + SWINGS))
}

/** Moves whoever fishes, and has those on the bench clap for its fish. */
export function goFishing(clock: number, spots: ReadonlyMap<Walker, Point3 & { activity: Activity; scale: number }>) {
  const [fisher, post] = [...spots].find(([, { activity }]) => activity === "fisher") ?? []
  if (!fisher || !post) return
  const t = sinceItSetOut(clock)
  const { walks, shows } = CATCH
  const isGoing = t >= walks + shows
  const away = isGoing ? clamp((t - walks - shows) / walks) : 1 - clamp(t / walks)
  const isShowing = away === 0
  fisher.fromZ = fisher.toZ = post.z - away * OUTSIDE * post.scale
  fisher.heading = -Math.PI * clamp((t - walks - shows) / TURNS_ROUND + 1)
  fisher.rest!.pose = isShowing ? "show" : "walk"
  Object.assign(currentStep(fisher)!.stay!, {
    offset: clock - (isShowing ? t - walks : t),
    hidden: away * OUTSIDE > HIDDEN || undefined,
    color: FISH[Math.floor((clock + HEAD_START) / CATCH.ends) % FISH.length],
  })
  for (const [{ rest }, { activity }] of spots)
    if (activity === "sit" && (rest?.pose === "sit" || rest?.pose === "clap")) rest.pose = isShowing ? "clap" : "sit"
}
