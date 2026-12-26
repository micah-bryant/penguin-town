import { ahead, currentStep, pick, type Walker } from "./cast"
import type { Costume, Point3 } from "./plan"
import { DRESSING, turnOf } from "./pose"
import type { Activity } from "./rooms"

// Two at the fitting rooms of the Sport Shop: one after the other goes behind the curtain, comes out in something else and
// turns around in it, and hears from the other one how it looks. The second thing each tries is what it buys.
// In the changing room of the Gift Shop one alone puts on something, and keeps it.

/** What there is to try on. None of it is a hat, as everybody has one at Christmas. */
const SPORTSWEAR = ["hockeyShirt", "scarf", "cheerDress", "raceVest"] as const satisfies Costume[]
/** How far behind where they stand they change, before the room is enlarged. */
const BEHIND_CURTAIN = 0.65

/** How far behind the curtain whoever tries on something is, 0 to 1. */
function awayAt(time: number): number {
  const { t, isOwn } = turnOf(DRESSING, time)
  const { goes, gone, comes, back } = DRESSING
  if (!isOwn || t < goes || t > back) return 0
  return Math.min(1, (t - goes) / (gone - goes), (back - t) / (back - comes))
}

/** Has them go in and out, and changes what they have on while nobody sees them. */
export function changeClothes(clock: number, spots: ReadonlyMap<Walker, Point3 & Mark>) {
  const all = [...spots].filter(([{ rest }, { activity }]) => activity === "change" && rest)
  for (const [walker, spot] of all) {
    if (walker.rest!.pose !== "dress") continue
    const { stay } = currentStep(walker)!
    const time = clock - stay!.offset!
    const { k, t, isOwn } = turnOf(DRESSING, time)
    const away = awayAt(time)
    const place = ahead(spot, spot.heading, -away * BEHIND_CURTAIN * spot.scale)
    Object.assign(walker, { fromX: place.x, toX: place.x, fromZ: place.z, toZ: place.z })
    if (away > 0) walker.rest!.pose = "walk"
    const [other, there] = all.find(([each]) => each !== walker)!
    const isGoing = isOwn && t < DRESSING.gone
    const isBack = isOwn && t < DRESSING.turned
    walker.heading = isGoing
      ? spot.heading + Math.PI
      : isBack
        ? spot.heading
        : Math.atan2(there.x - spot.x, there.z - spot.z)
    const { hangout } = walker.outing!
    const isHidden = away === 1
    // Those who have been at it from the first picture on have something on already.
    const isDressed = k > 1 || (isOwn ? t > DRESSING.comes : k === 1)
    if ((isHidden && !stay!.hidden) || (isDressed && !hangout.wears))
      hangout.wears = pick(SPORTSWEAR.filter((each) => each !== hangout.wears && each !== other.outing!.hangout.wears))
    stay!.hidden = isHidden || undefined
  }
}

/** What there is to put on in the Gift Shop, and how long after going in that is done, in seconds. */
const GIFTS = ["scarf", "cheerDress", "party", "movie"] as const satisfies Costume[]
const PUT_ON = 4

export function putOnGifts(spots: ReadonlyMap<Walker, { activity: Activity }>) {
  for (const [{ rest, outing }, { activity }] of spots)
    if (activity === "tryOn" && rest && rest.time > PUT_ON) outing!.hangout.wears ??= pick(GIFTS)
}

interface Mark {
  activity: Activity
  heading: number
  scale: number
}
