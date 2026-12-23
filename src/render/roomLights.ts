import type { RoomName } from "../sim/rooms"
import type { Bits } from "./held"
import { BEAT } from "./poses"

/** How much rooms are enlarged after they are built: ROOM_SCALE in blender/build_all.py. */
const ENLARGED = 1.55
/** The Night Club's floor: how many tiles across and deep, the middle of the first, and how far apart they are, as in blender/rooms/nightClub.py. */
const FLOOR = { across: 6, deep: 4, x: -1.27, z: 1.51, apartX: 0.508, apartZ: 0.513, y: 0.057 }
/** How large each light is: a little more than the tile it covers, on all sides. */
const WIDE = { x: 0.464 * ENLARGED, y: 0.014 * ENLARGED, z: 0.469 * ENLARGED }
/** TILES there, so that the corners match. */
const TILE_COLORS = [0xf03ad0, 0xff9a1e, 0xffee2e, 0xc8f03a, 0xf0281e] as const

/** So many beats a second: slow enough that nothing ever flashes more than twice in one. */
const BEATS = BEAT / Math.PI

/** Lights up the floor in time with the dancers. On each beat every tile changes, and the stripes of color move on over it. */
function danceFloor(lights: Bits, time: number) {
  const beat = Math.floor(time * BEATS)
  for (let i = 0; i < FLOOR.across; i++)
    for (let k = 0; k < FLOOR.deep; k++) {
      if ((i === 0 || i === FLOOR.across - 1) && (k === 0 || k === FLOOR.deep - 1)) continue // the cut corners stay as they are
      const color = TILE_COLORS[(i * 2 + k * 3 + beat * 3) % TILE_COLORS.length]!
      const [x, z] = [(FLOOR.x + i * FLOOR.apartX) * ENLARGED, (FLOOR.z - k * FLOOR.apartZ) * ENLARGED]
      lights.add("light", color, x, FLOOR.y * ENLARGED, z, WIDE.x, WIDE.y, WIDE.z)
    }
}

const LIGHTS: Partial<Record<RoomName, (lights: Bits, time: number) => void>> = { nightClub: danceFloor }

/** Adds the lights of a room that change with the music, after so many seconds of it. */
export function addRoomLights(bits: Bits, room: RoomName, time: number) {
  LIGHTS[room]?.(bits.from({ x: 0, y: 0, z: 0, heading: 0 }), time)
}
