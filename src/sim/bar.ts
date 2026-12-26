import { currentStep, type Walker } from "./cast"
import type { Point3 } from "./plan"
import { BLEND, BREW, WIPE } from "./pose"
import { type Activity, activityEntry } from "./rooms"

// Behind the counters of the Coffee Shop: the barista, whose coffees a waiter takes to the tables, and somebody who mixes
// smoothies for those on the stools.

type Spots = ReadonlyMap<Walker, Point3 & { activity: Activity; heading: number }>

/** How many coffees there is room for on the counter. */
const MOST_CUPS = 3
/** How long those behind a counter do nothing when nobody wants anything, in seconds. */
const PAUSE = 7
/** How fast whoever mixes turns to a guest, in radians a second. */
const TURNING = 0.45
/** What smoothies there are: strawberry, mango, grape and kiwi. */
export const FLAVORS = [0xf06a86, 0xf7a32a, 0x9a5fd0, 0x86c440]

/** Those who sit before nothing until it is brought, whoever has waited longest first. */
export const waiting = (spots: Spots, ...activities: Activity[]) =>
  [...spots]
    .filter(([{ rest }, { activity }]) => activities.includes(activity) && rest?.seconds === Infinity)
    .map(([guest]) => guest)
    .toSorted((a, b) => b.rest!.time - a.rest!.time)

/** Gives somebody what it has waited for. */
export function give(guest: Walker, activity: Activity, color?: number) {
  const { pose, seconds } = activityEntry(activity)
  Object.assign(currentStep(guest)!.stay!, { pose, seconds, color, bubble: undefined }) // by which food gets less
  Object.assign(guest.rest!, { pose, seconds, time: 0 })
}

/** Everybody behind the counters is busy already when the room opens. */
export function openBar(spots: Spots) {
  const barista = at(spots, "barista")
  if (barista) {
    barista.rest!.time = BREW.pours + 1
    currentStep(barista)!.stay!.cups = MOST_CUPS
    currentStep(at(spots, "wait")!)!.gear = "emptyTray"
  }
  const mixer = at(spots, "mixer")
  if (!mixer) return
  mixer.rest!.time = BLEND.whirls + 1
  currentStep(mixer)!.stay!.color = FLAVORS[0]
}

export function tendBar(spots: Spots, seconds: number) {
  const barista = at(spots, "barista")
  if (barista) brew(barista, spots)
  const mixer = at(spots, "mixer")
  if (mixer) blend(mixer, spots.get(mixer)!, waiting(spots, "smoothie")[0], seconds)
}

const at = (spots: Spots, wanted: Activity) => [...spots].find(([, { activity }]) => activity === wanted)?.[0]

/** Whether somebody with nothing to do for so long is at the counter with a cloth, which it puts away before it goes on. */
const isWiping = (idle: number) => idle % WIPE.every > WIPE.from && idle % WIPE.every < WIPE.to

/** Makes a coffee when somebody orders or waits for one, and else now and then, as long as there is room for it. */
function brew(barista: Walker, spots: Spots) {
  const { rest } = barista
  const stay = currentStep(barista)!.stay!
  if (rest!.time < BREW.ends || stay.cups === MOST_CUPS || isWiping(rest!.time - BREW.ends)) return
  const isWanted = [...spots].some(([guest, { activity }]) => activity === "order" && guest.rest)
  if (!isWanted && waiting(spots, "drink").length === 0 && rest!.time < BREW.ends + PAUSE) return
  stay.cups!++
  rest!.time = 0
}

/** Takes a coffee from the counter, if one is ready there, and the barista isn't just putting down the next one beside it. */
export function takeCoffee(spots: Spots): boolean {
  const barista = at(spots, "barista")!
  const { stay } = currentStep(barista)!
  const { time } = barista.rest!
  if (stay!.cups === (time < BREW.ready ? 1 : 0) || (time > BREW.back && time < BREW.ready)) return false
  stay!.cups!--
  return true
}

/** Mixes a smoothie, which then stands there while the counter is wiped until a guest comes, and slides it over to that. */
function blend(mixer: Walker, post: Point3 & { heading: number }, guest: Walker | undefined, seconds: number) {
  const rest = mixer.rest!
  const { stay } = currentStep(mixer)!
  const { filled, slides, served, ends } = BLEND
  if (guest && rest.time > filled && rest.time < filled + WIPE.from) rest.time = slides
  if (!guest && rest.time > slides && rest.time < ends) rest.time = filled
  const isServing = rest.time >= slides && rest.time < ends
  const toward = guest && isServing ? Math.atan2(guest.toX - post.x, guest.toZ - post.z) : post.heading
  const far = toward - mixer.heading
  mixer.heading += Math.sign(far) * Math.min(Math.abs(far), TURNING * seconds)
  if (guest && isServing && rest.time >= served) {
    give(guest, "smoothie", stay!.color)
    rest.time = ends
  } else if (rest.time > ends + (guest ? 1 : PAUSE) && !isWiping(rest.time - ends)) {
    stay!.color = FLAVORS[(FLAVORS.indexOf(stay!.color!) + 1) % FLAVORS.length]
    rest.time = 0
  }
}
