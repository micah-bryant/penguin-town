import { expect, test, vi } from "vitest"
import { isMoving } from "../../src/render/moving"
import { THING_TYPES } from "../../src/sim/catalog"
import { GAMES, type RoomName, ROOMS } from "../../src/sim/rooms"
import { type Point, readGlb, surfaceOf, trianglesOf } from "./glb"
import { atTheMiddle, doingAt, standingTriangles } from "./walks"

// Wherever a penguin stays, something is right under it: it neither floats nor sinks in. The heights are written by hand
// for the outdoors, and the models are made elsewhere, so nothing else would notice when one of them changes.

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false }))

/** How far off a penguin may be, up or down: a tenth of its height. */
const CLOSE = 0.045
/** How far from its middle a penguin still rests on something, such as the crest of a log. */
const SEAT = 0.08

/** How high what a penguin rests on at a point is. */
const support = (surface: ReturnType<typeof surfaceOf>, [x, up, z]: Point, above: number) =>
  Math.max(
    ...[
      [0, 0],
      [SEAT, 0],
      [-SEAT, 0],
      [0, SEAT],
      [0, -SEAT],
    ].map(([dx, dz]) => surface([x + dx!, up, z + dz!], above)),
  )

test("outdoors, every penguin that stays somewhere has its feet or its seat on something", () => {
  const off = THING_TYPES.flatMap((type) => {
    const surface = surfaceOf(standingTriangles(type))
    return doingAt(atTheMiddle(type)).flatMap(({ key, steps }) =>
      steps.flatMap(({ x, y, z, stay }) => {
        // Not those in the cave, down the manhole, or in the boat, which isn't part of the Dock.
        if (!stay || stay.hidden || stay.aboard || stay.pose === "peek") return []
        const under = Math.max(y <= 0.08 ? 0 : -Infinity, support(surface, [x, y, z], CLOSE))
        return Math.abs(y - under) > CLOSE ? [`${key} ${stay.pose}: ${(y - under).toFixed(2)}`] : []
      }),
    )
  })
  expect([...new Set(off)]).toEqual([])
})

test("in rooms, every mark for a penguin is on something, unless it swims or is up a ladder", () => {
  const off = (Object.keys(ROOMS) as RoomName[]).flatMap((room) => {
    const surface = surfaceOf(trianglesOf(`rooms/${room}`))
    return readGlb(`rooms/${room}`).gltf.nodes.flatMap(({ name, translation: [x, y, z] = [0, 0, 0] }) => {
      const kind = name.match(/^([a-zA-Z]+)-\d+$/)?.[1]
      if (!kind || kind in GAMES || isMoving(kind) || ["aisle", "swim", "petRound", "ladder", "rigging"].includes(kind))
        return []
      const gap = y! - support(surface, [x!, y!, z!], CLOSE)
      return Math.abs(gap) > CLOSE ? [`${room} ${kind}`] : []
    })
  })
  expect([...new Set(off)]).toEqual([])
})
