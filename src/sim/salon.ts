import type { Walker } from "./cast"
import type { Activity } from "./rooms"

/** Has those who dry or wash hair do so only while somebody sits before them for that. */
export function attend(spots: ReadonlyMap<Walker, { activity: Activity }>) {
  const isBusy = [...spots].some(([{ rest }, { activity }]) => activity === "salon" && rest)
  for (const [{ rest }, { activity }] of spots)
    if ((activity === "style" || activity === "shampoo") && rest) rest.pose = isBusy ? activity : "stand"
}
