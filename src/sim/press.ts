import { ahead, currentStep, type Walker } from "./cast"
import type { Gear, Point3, Step } from "./plan"
import { between, REACH, TYPING } from "./pose"
import type { Activity } from "./rooms"

// The newspaper of the Book Room. It comes off the press into a bin, from where somebody takes a stack to the news desk and hands
// one to each guest who comes for it. The editor types a page of it, and takes that to the press if it is good.

type Place = Point3 & { heading: number }
type Spots = ReadonlyMap<Walker, Place & { activity: Activity }>

/** How long a paper takes to print, in seconds, how many fit into the bin, by which the press stops, and how many make a stack. */
export const PRINTS = { every: 12, most: 8, stack: 6 }
/** How thick a folded newspaper is. */
export const NEWSPAPER = 0.02
/** With how few on the news desk more are fetched. */
const FEW = 3
/** How long a guest stands there with its paper before it goes, in seconds. */
const LOOKS = 1
/** Where the papers in the bin and on the desk are for whoever reaches out for them, and the slot of the press. */
const [IN_BIN, ON_DESK, IN_PRESS] = [
  { ahead: 0.62, up: 0.07 },
  { ahead: 0.53, up: 0.313 },
  { ahead: 0.5, up: 0.24 },
]

export class Press {
  /** How many papers have been printed, the share of the next one included. */
  printed = 0.3
  inBin = 3
  onDesk = 4
  /** Who is handing a paper to whom. */
  sale: { seller: Walker; guest: Walker } | undefined
  /** Whether whoever is out for a stack has taken it by now, or put it down. */
  #isDone = false

  /** The editor is in the middle of a page when the room opens. */
  open(spots: Spots) {
    for (const [{ rest }, { activity }] of spots) if (activity === "editor") rest!.time = 9
  }

  /** Prints as long as there is room in the bin, and has whoever is at the news desk see to that and to the guests. */
  advance(seconds: number, spots: Spots) {
    if (this.inBin < PRINTS.most) {
      const before = Math.floor(this.printed)
      this.printed += seconds / PRINTS.every
      this.inBin += Math.floor(this.printed) - before
      if (this.inBin === PRINTS.most) this.printed = Math.floor(this.printed) // so that none stops in the air
    }
    const [seller, desk] = [...spots].find(([, { activity }]) => activity === "staff") ?? []
    if (!seller?.rest || !desk) return
    if (seller.rest.seconds === Infinity) this.#sell(seller, desk, spots)
    else this.#move(seller)
  }

  #move(seller: Walker) {
    const isThere = seller.rest!.time >= REACH.there
    if (isThere && !this.#isDone) {
      if (currentStep(seller)!.stay!.puts) this.onDesk += PRINTS.stack
      else this.inBin -= PRINTS.stack
    }
    this.#isDone = isThere
  }

  /** Hands a paper to whoever has waited longest. */
  #sell(seller: Walker, desk: Place, spots: Spots) {
    const rest = seller.rest!
    if (!this.sale) {
      const [next] = [...spots]
        .filter(([guest, { activity }]) => activity === "paper" && guest.rest && !currentStep(guest)!.gear)
        .map(([guest]) => guest)
        .toSorted((a, b) => b.rest!.time - a.rest!.time)
      if (!next || this.onDesk === 0) return
      this.sale = { seller, guest: next }
      next.rest!.pose = "hold" // its flippers out for it
      Object.assign(rest, { pose: "reach", time: 0 })
    }
    const { guest } = this.sale
    const [there, back] = [between(rest.time, 0, REACH.there), between(rest.time, REACH.there, REACH.ends)]
    const toward = Math.atan2(guest.toX - seller.toX, guest.toZ - seller.toZ)
    seller.heading = desk.heading + (toward - desk.heading) * (there - back)
    const step = currentStep(guest)!
    if (rest.time >= REACH.there && !step.gear) {
      step.gear = "newspaper"
      guest.rest!.seconds = guest.rest!.time + LOOKS
      this.onDesk--
    }
    if (rest.time < REACH.ends) return
    Object.assign(rest, { pose: "stand", time: 0 })
    this.sale = undefined
  }

  /** Whether whoever is at the news desk is to go for more. Right after a sale it sees first to who else waits. */
  isShort({ rest }: Walker): boolean {
    return rest?.seconds === Infinity && rest.time > 0 && !this.sale && this.onDesk <= FEW && this.inBin >= PRINTS.stack
  }
}

/** Whether an editor has a page to take to the press. The one before that it threw away. */
export const hasGoodPage = ({ rest }: Walker) => rest?.pose === "type" && rest.time >= TYPING.ends + TYPING.decides

const withGear =
  (gear?: Gear) =>
  ({ x, y, z }: Point3): Step => ({ x, y, z, gear })

/** What it reaches for is so far before it and so high up. */
const reachAt = (place: Place, gear: Gear, what: "takes" | "puts", at: typeof IN_BIN): Step => ({
  ...withGear(gear)(place),
  stay: {
    pose: "reach",
    seconds: REACH.ends,
    heading: place.heading,
    [what]: { ...ahead(place, place.heading, at.ahead), y: place.y + at.up },
  },
})

/** From the news desk to the bin for a stack of papers, and back with that, to put it on those that are left. */
export const fetching = (desk: Place, bin: Place, way: Point3[], left: number): Step[] => [
  ...[...way, bin].map(withGear()),
  reachAt(bin, "papers", "takes", IN_BIN),
  ...way.toReversed().map(withGear("papers")),
  reachAt(desk, "papers", "puts", { ...ON_DESK, up: ON_DESK.up + left * NEWSPAPER }),
  { ...withGear()(desk), stay: { pose: "stand", seconds: Infinity, heading: desk.heading } },
]

/** From the typewriter to the press with a page, and back to type the next one. */
export const bringing = (chair: Place, feed: Place, way: Point3[]): Step[] => [
  ...way.map(withGear("page")),
  reachAt(feed, "page", "puts", IN_PRESS),
  ...way.toReversed().map(withGear()),
  { ...withGear()(chair), stay: { pose: "type", seconds: Infinity, heading: chair.heading } },
]
