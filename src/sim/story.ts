import { currentStep, type Walker } from "./cast"
import { type Pose, STORY } from "./pose"
import type { Activity } from "./rooms"

// Somebody in the Book Room reads stories aloud from a big book, for those who sit down on the floor before it.

type Spots = ReadonlyMap<Walker, { activity: Activity }>

/** How many have to be there for a story to begin. */
const ENOUGH = 2
/** How long they are startled, and how far into a story it is when the room opens, in seconds. */
const [STARTLED, HEAD_START] = [2.2, 12]
/** How much later each of them gets up than the one before. */
const PARTING = 1.4

const tellerOf = (spots: Spots) => [...spots].find(([, { activity }]) => activity === "tell")?.[0]

/** A story is under way when the room opens. */
export function openBook(spots: Spots) {
  const teller = tellerOf(spots)
  if (teller) teller.rest!.time = HEAD_START
}

/** Goes on with the story, or waits for more to come to these `places`, where they listen. */
export function tellStory(spots: Spots, places: readonly string[]) {
  const teller = tellerOf(spots)
  if (!teller) return
  const [story, stay] = [teller.rest!, currentStep(teller)!.stay!]
  const listeners = [...spots].flatMap(([{ rest }, { activity }]) => (activity === "listen" && rest ? [rest] : []))
  if (story.time >= STORY.over) story.time = 0
  if (story.time < STORY.begins) stay.company = places
  else if (stay.company && listeners.length < ENOUGH) story.time = 0
  else stay.company = undefined
  const isOn = !stay.company
  for (const [i, rest] of listeners.entries()) {
    rest.pose = isOn ? listening(story.time) : "sit"
    // Whoever came before the best part leaves when the story is over, and the others stay for the next one.
    if (isOn && story.time - rest.time < STORY.scares) rest.seconds = rest.time + STORY.over - story.time + i * PARTING
  }
}

function listening(time: number): Pose {
  if (time >= STORY.scares && time < STORY.scares + STARTLED) return "gasp"
  return time >= STORY.ends ? "clap" : "sit"
}
