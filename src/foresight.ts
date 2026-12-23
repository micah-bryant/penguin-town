import { loadAhead } from "./render/assets"
import { roomBehind, type RoomName, ROOMS } from "./sim/rooms"
import { TOWN } from "./sim/town"

// Guesses which rooms the player opens next, so that those can be fetched while nothing else is. A wrong guess costs a
// download that nobody needed, so there are few: the building that is being looked at from near, and what is behind the
// doors of the room on show.

/** How near the camera has to be, in tiles. It starts about 85 away. */
const NEAR = 45
/** How far a building may be from the middle of the picture. */
const ASIDE = 5
/** For how long it has to be looked at, in seconds. */
const LOOKS = 0.6

const WAYS_IN = TOWN.flatMap(({ type, x, z }) => {
  const room = roomBehind(type)
  return room ? [{ room, x, z }] : []
})

/** The room of the building that is looked at, if the camera is near enough to tell. */
export function lookedAt(target: { x: number; z: number }, distance: number): RoomName | undefined {
  if (distance > NEAR) return undefined
  const away = (way: { x: number; z: number }) => Math.hypot(way.x - target.x, way.z - target.z)
  const nearest = WAYS_IN.reduce((best, way) => (away(way) < away(best) ? way : best))
  return away(nearest) < ASIDE ? nearest.room : undefined
}

/** Whether the connection is slow, or the player has asked their browser to save data. Not every browser tells. */
function savesData() {
  const { connection } = navigator as { connection?: { saveData?: boolean; effectiveType?: string } }
  return connection?.saveData === true || /[23]g/.test(connection?.effectiveType ?? "")
}

const fetchQuietly = (room: RoomName) => {
  if (!savesData()) loadAhead(room)
}

/** Fetches the rooms behind the doors of the one on show. */
export function expectBehindDoors(room: RoomName) {
  for (const { to } of ROOMS[room]!.doors ?? []) fetchQuietly(to)
}

/** Returns what to call with each picture of the island: it fetches a room once its building has been looked at for a while. */
export function createForesight() {
  const fetched = new Set<RoomName>()
  let guess: RoomName | undefined
  let looked = 0
  return (target: { x: number; z: number }, distance: number, seconds: number) => {
    const room = lookedAt(target, distance)
    looked = room === guess ? looked + seconds : 0
    guess = room
    if (!room || looked < LOOKS || fetched.has(room)) return
    fetched.add(room)
    fetchQuietly(room)
  }
}
