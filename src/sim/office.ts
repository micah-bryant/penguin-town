import { ahead, currentStep, type Walker } from "./cast"
import type { Point3 } from "./plan"
import { between, CALL } from "./pose"
import type { Activity } from "./rooms"
import { isSamePlace } from "./ways"

// In the Phone Office: a call is taken at the reception and noted down, and a messenger runs with the note to somebody at a
// desk, who telephones about it. The boss sleeps until its own telephone rings.

type Seat = Point3 & { activity: Activity; heading: number; scale: number }
type Spots = ReadonlyMap<Walker, Seat>

/** How long the messenger is back before the telephone rings again. */
const PAUSE = 4
/** For how long after it is written a note is sent, if somebody is at a desk. */
const SENDS = 2
/** How often the boss is called, and how long it takes to start up. */
const [SLEEPS, WAKES] = [31.4, 0.7]
/** How long a note takes from a desk into the messenger's flippers, or out of them onto one, in seconds. */
export const HANDS_OVER = 0.9
/** How long the messenger takes to turn around with it. */
export const TURNS_AROUND = 0.4
/** Where notes lie on the desk before somebody, before the room is enlarged, as in blender/rooms/phoneOffice.py. */
const NOTES = { ahead: 0.36, side: -0.21, up: 0.2 }

/** Where the notes of whoever sits somewhere are. */
export function notesOf(seat: Seat): Point3 {
  const { heading, scale } = seat
  const beside = ahead(ahead(seat, heading, NOTES.ahead * scale), heading + Math.PI / 2, NOTES.side * scale)
  return { ...beside, y: seat.y + NOTES.up * scale }
}

const at = (spots: Spots, wanted: Activity) => [...spots].find(([, { activity }]) => activity === wanted)

/** Everybody is busy already when the room opens. */
export function openOffice(spots: Spots) {
  const [operator] = at(spots, "operator") ?? []
  if (operator) operator.rest!.time = CALL.talks + 2
  const [typist] = at(spots, "typist") ?? []
  if (typist) typist.rest!.time = CALL.ends
  const [boss] = at(spots, "boss") ?? []
  if (boss) boss.rest!.time = CALL.ends + 4
}

/** Goes on with the calls. Returns who is to take a note from where to whom, if one has just been written. */
export function runOffice(spots: Spots) {
  const [boss] = at(spots, "boss") ?? []
  if (boss) wake(boss)
  const [operator, desk] = at(spots, "operator") ?? []
  const [messenger, post] = at(spots, "messenger") ?? []
  if (!operator || !messenger) return undefined
  const { rest } = messenger
  const call = operator.rest!
  if (rest) turnAround(messenger, post!.heading)
  const puts = rest && currentStep(messenger)!.stay!.puts
  if (puts && rest.time >= HANDS_OVER) telephone(spots, puts)
  if (rest?.seconds === Infinity && call.time > CALL.written + SENDS && rest.time > PAUSE) call.time = 0
  const isAtNotes =
    between(call.time, CALL.ends, CALL.ends + 0.4) - between(call.time, CALL.written - 0.4, CALL.written)
  operator.heading = desk!.heading - isAtNotes * 0.5
  call.pose = call.time > CALL.ends && call.time < CALL.written ? "write" : "phone"
  if (rest?.seconds !== Infinity || call.time < CALL.written || call.time > CALL.written + SENDS) return undefined
  // To whoever has been off the telephone for longest.
  const [guest, to] =
    [...spots]
      .filter(([walker, { activity }]) => activity === "desk" && walker.rest && walker.rest.time > CALL.ends)
      .toSorted(([a], [b]) => b.rest!.time - a.rest!.time)[0] ?? []
  if (!guest || !to) return undefined
  guest.rest!.seconds = Math.max(guest.rest!.seconds, guest.rest!.time + 12) // so that it is still there
  return { messenger, post: post!, from: notesOf(desk!), to }
}

/** The messenger has turned to where it goes before it sets out, and the note with it. */
function turnAround(messenger: Walker, from: number) {
  const { rest, outing, toX, toZ } = messenger
  const next = outing!.hangout.steps[outing!.step + 1]
  if (!next || !currentStep(messenger)!.stay!.takes) return
  const far = Math.atan2(next.x - toX, next.z - toZ) - from
  messenger.heading =
    from + Math.atan2(Math.sin(far), Math.cos(far)) * between(rest!.time, HANDS_OVER, HANDS_OVER + TURNS_AROUND)
}

/** Whoever has just been given a note calls somebody about it. */
function telephone(spots: Spots, notes: Point3) {
  const [{ rest }] = [...spots].find(
    ([walker, seat]) => seat.activity === "desk" && walker.rest && isSamePlace(notesOf(seat), notes),
  ) ?? [{}]
  if (!rest || rest.time < CALL.ends) return
  rest.time = 0
  rest.seconds = CALL.ends + 5
}

function wake({ rest }: Walker) {
  if (rest!.time > SLEEPS) rest!.time = 0
  const { time } = rest!
  rest!.pose = time < WAKES || time > CALL.ends ? "doze" : time < CALL.picks ? "gasp" : "phone"
}
