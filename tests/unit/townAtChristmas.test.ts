import { Vector3 } from "three"
import { expect, test, vi } from "vitest"
import { loadRoom } from "../../src/render/assets"
import { catalogEntry } from "../../src/sim/catalog"
import { AT_CHRISTMAS } from "../../src/sim/layout"
import { hangoutsAt } from "../../src/sim/outdoors"
import { ROOMS, type RoomName } from "../../src/sim/rooms"
import { distanceFrom, heightAt, isOpen, TOWN, wayTo } from "../../src/sim/town"
import { loadFromDisk } from "./glb"

// The island as it is at Christmas, when more stands on it. It has to pass the tests of the town and its crowds too.

vi.mock("../../src/christmas", () => ({ CHRISTMAS: true }))
await import("./town.test")
await import("./crowds.test")

/** What penguins do at one of them. */
const posesAt = (type: string) =>
  hangoutsAt(
    TOWN.filter((thing) => thing.type === type),
    wayTo,
  ).flatMap(({ steps }) => steps.flatMap(({ stay }) => stay?.pose ?? []))

test("the giant snowman and the log cabin are there, with penguins at both", () => {
  expect(TOWN).toEqual(expect.arrayContaining([...AT_CHRISTMAS]))
  expect(posesAt("giantSnowman")).toEqual(expect.arrayContaining(["lift", "decorate", "throw", "dance"]))
  expect(posesAt("logCabin")).toEqual(expect.arrayContaining(["drink", "read", "toast", "decorate", "wave"]))
})

test("they stand on free, level ground, where no tree hides them", () => {
  for (const thing of AT_CHRISTMAS) {
    const { x, z } = thing
    expect(isOpen(Math.round(x), Math.round(z)), thing.type).toBe(false)
    expect(heightAt(x, z), `the ground under the ${thing.type}`).toBe(0) // not a bank
    // One sees it from the south, where the view starts.
    const aside = catalogEntry(thing.type).width * thing.size * 0.4
    for (let south = z; south < z + 4; south += 0.25)
      for (const across of [x - aside, x, x + aside])
        for (const other of TOWN.filter(({ type }) => /pine/i.test(type)))
          expect(distanceFrom(other, [across, south]), `${other.type} before the ${thing.type}`).toBeGreaterThan(0)
  }
})

test("every room opens with its decorations, and its surfaces face the way that their triangles do", async () => {
  loadFromDisk()
  const [a, b, c, normal] = [0, 1, 2, 3].map(() => new Vector3()) as [Vector3, Vector3, Vector3, Vector3]
  for (const room of Object.keys(ROOMS) as RoomName[]) {
    const { index, attributes } = (await loadRoom(room)).model.geometry
    const isOff = (i: number) => {
      const corners = [0, 1, 2].map((k) => index!.getX(i + k))
      for (const [k, at] of [a, b, c].entries()) at.fromBufferAttribute(attributes.position!, corners[k]!)
      const face = b.sub(a).cross(c.sub(a)).normalize()
      return corners.some((corner) => normal.fromBufferAttribute(attributes.normal!, corner).dot(face) < 0.5)
    }
    const firsts = Array.from({ length: index!.count / 3 }, (_, i) => 3 * i)
    expect(firsts.filter(isOff).length / firsts.length, room).toBeLessThan(0.1)
  }
})
