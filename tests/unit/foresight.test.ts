import { beforeEach, expect, test, vi } from "vitest"
import { createForesight, expectBehindDoors, lookedAt } from "../../src/foresight"
import { loadAhead } from "../../src/render/assets"
import { START_VIEW } from "../../src/render/scene"
import { roomBehind } from "../../src/sim/rooms"
import { TOWN } from "../../src/sim/town"

vi.mock("../../src/render/assets", () => ({ loadAhead: vi.fn<(room: string) => void>() }))
beforeEach(() => void vi.mocked(loadAhead).mockClear())

const dojo = TOWN.find(({ type }) => type === "dojo")!
/** One of each building, as there are several igloos beside each other. */
const passed = [...new Map(TOWN.filter(({ type }) => roomBehind(type)).map((thing) => [thing.type, thing])).values()]
const fetched = () => vi.mocked(loadAhead).mock.calls.map(([room]) => room)

test("nothing is expected of somebody who sees the whole island", () => {
  const [x, y, z] = START_VIEW.position
  const [left, , front] = START_VIEW.target
  expect(lookedAt({ x: left, z: front }, Math.hypot(x - left, y, z - front))).toBeUndefined()
  expect(lookedAt(dojo, 80)).toBeUndefined()
})

test("a building looked at from near for a while is fetched once, and those passed by aren't", () => {
  const foresee = createForesight()
  for (const { x, z } of passed) foresee({ x, z }, 20, 0.5)
  expect(fetched()).toEqual([])
  for (let i = 0; i < 30; i++) foresee(dojo, 20, 0.1)
  expect(fetched()).toEqual(["dojo"])
})

test.each([{ saveData: true }, { effectiveType: "3g" }])("nothing is fetched ahead with %o", (connection) => {
  vi.stubGlobal("navigator", { connection })
  expectBehindDoors("hotel")
  vi.unstubAllGlobals()
  expect(fetched()).toEqual([])
})

test("in a room, only what is behind its doors is fetched", () => {
  expectBehindDoors("hotel")
  expect(fetched()).toEqual(["spa", "rooftop"])
  expectBehindDoors("school")
  expect(fetched()).toHaveLength(2)
})
