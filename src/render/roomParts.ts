import { ESCALATOR, stepsAt } from "../sim/escalator"
import { curtainAt } from "../sim/play"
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

/** The curtain of the Theater: its middle, how far it goes to either side, how high it hangs and how far down, as in blender/rooms/theater.py. */
const CURTAIN = { x: 0.55, z: -0.86, half: 2.6, bottom: 0.27, top: 1.65 }
/** How many folds each half of it has, and how much of its width is left when it is open. */
const [FOLDS, GATHERED] = [9, 0.17]

/** Two halves in folds, which move apart and together. */
function curtain(bits: Bits, time: number) {
  const { x, z, half, bottom, top } = CURTAIN
  const wide = (half * (1 - curtainAt(time) * (1 - GATHERED))) / FOLDS
  for (const side of [-1, 1])
    for (let k = 0; k < FOLDS; k++) {
      const across = x + side * (half - (k + 0.5) * wide)
      const color = k % 2 ? 0xc23a42 : 0xb02a34
      const [w, deep] = [Math.max(0.07, wide * 1.15) * ENLARGED, 0.13 * ENLARGED]
      bits.add("stick", color, across * ENLARGED, bottom * ENLARGED, z * ENLARGED, w, (top - bottom) * ENLARGED, deep)
    }
}

/** The Mall's escalators: how far to either side, where they start and end, how high they go and how wide a step is, as in blender/rooms/mall.py, and how much that is enlarged. */
const ESCALATORS = { x: 0.75, foot: 0.42, head: -0.74, up: 0.62, wide: 0.5, enlarged: 1.7 }

/** The steps go up on the left and down on the right, each with a yellow edge. */
function escalators(bits: Bits, time: number) {
  const { x, foot, head, up, wide, enlarged } = ESCALATORS
  const half = 0.5 / ESCALATOR.steps
  for (const side of [-1, 1])
    for (const share of stepsAt(time)) {
      const middle = side < 0 ? share : 1 - share
      // Those at the ends are partly under the floor already.
      const [front, back] = [Math.max(0, middle - half), Math.min(1, middle + half)]
      if (back <= front) continue
      const top = up * Math.min(1, middle) * enlarged - 0.006
      const [z, deep] = [foot + ((head - foot) * (front + back)) / 2, (foot - head) * (back - front)]
      bits.add("box", 0x5a626e, side * x * enlarged, top - 0.08, z * enlarged, wide * enlarged, 0.16, deep * enlarged)
      const edge = (z + deep / 2) * enlarged - 0.012
      bits.add("box", 0xd0b03a, side * x * enlarged, top - 0.01, edge, wide * enlarged, 0.026, 0.03)
    }
}

const PARTS: Partial<Record<RoomName, (bits: Bits, time: number) => void>> = {
  nightClub: danceFloor,
  theater: curtain,
  mall: escalators,
}

/** Adds what changes in a room itself, such as its lights, after so many seconds there. */
export function addRoomParts(bits: Bits, room: RoomName, time: number) {
  PARTS[room]?.(bits.from({ x: 0, y: 0, z: 0, heading: 0 }), time)
}
