import { readFileSync } from "node:fs"
import { expect, test } from "vitest"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { type Activity, activityEntry, GAMES, type RoomName, ROOMS } from "../../src/sim/rooms"

interface Gltf {
  accessors: { count: number; min?: number[]; max?: number[] }[]
  materials: { name: string }[]
  nodes: { name: string }[]
  meshes: { primitives: { attributes: { POSITION: number }; indices: number; material: number }[] }[]
}

/** Reads the description at the start of a .glb file. */
function describeModel(name: string) {
  const file = readFileSync(`src/models/${name}.glb`)
  const { accessors, materials, meshes, nodes } = JSON.parse(
    file.toString("utf8", 20, 20 + file.readUInt32LE(12)),
  ) as Gltf
  const parts = meshes.flatMap((mesh) => mesh.primitives)
  const corners = parts.map((part) => accessors[part.attributes.POSITION]!)
  const edge = (axis: number, side: "min" | "max") => Math[side](...corners.map((corner) => corner[side]![axis]!))
  return {
    triangles: parts.reduce((sum, part) => sum + accessors[part.indices]!.count / 3, 0),
    nodes: nodes.map((node) => node.name),
    materials: parts.map((part) => materials[part.material]!.name),
    reachX: Math.max(-edge(0, "min"), edge(0, "max")),
    reachZ: Math.max(-edge(2, "min"), edge(2, "max")),
    bottom: edge(1, "min"),
  }
}

test.each(OBJECT_TYPES)(
  "the %s model fits its tiles, stands on the ground or reaches into the sea, and stays light",
  (type) => {
    const { kind, width, depth, at } = catalogEntry(type)
    const model = describeModel(type)
    expect(model.reachX).toBeLessThanOrEqual(width / 2 + 0.005)
    expect(model.reachZ).toBeLessThanOrEqual(depth / 2 + 0.005)
    expect(model.bottom).toBeCloseTo(at === "sea" ? -1.95 : 0, 1)
    expect(model.triangles).toBeLessThanOrEqual({ building: 4400, place: 5500, decoration: 470 }[kind])
    for (const material of model.materials) expect(["body", "glow"]).toContain(material)
  },
)

test("the penguin has feathers that take its color, and limbs that can move", () => {
  const { materials, nodes } = describeModel("penguin")
  expect(materials).toContain("tint")
  expect(nodes.toSorted()).toEqual(["leftFlipper", "leftFoot", "penguin", "rightFlipper", "rightFoot"])
})

test("the Snow Forts mark the middle of the clock's screen, where the game shows the time", () => {
  expect(describeModel("snowForts").nodes.filter((node) => /^clock-\d+$/.test(node))).toHaveLength(1)
})

const beyond = (room: RoomName) => (ROOMS[room]!.doors ?? []).map(({ to }) => to)

test("every building has a room, and every other room can be reached from one", () => {
  const buildings = OBJECT_TYPES.filter((type) => catalogEntry(type).kind === "building")
  const reached = new Set<RoomName>(buildings)
  for (const room of reached) for (const next of beyond(room)) reached.add(next)
  expect([...reached].toSorted()).toEqual(Object.keys(ROOMS).toSorted())
})

/** What a room's model marks, such as "aisle", "door" or "chess". */
const markedIn = (room: RoomName) =>
  describeModel(`rooms/${room}`).nodes.flatMap((node) => node.match(/^([a-zA-Z]+)-\d+$/)?.[1] ?? [])

test("every game can be played somewhere, by tapping what is marked for it", () => {
  const games = new Set((Object.keys(ROOMS) as RoomName[]).flatMap(markedIn).filter((place) => place in GAMES))
  expect(games).toEqual(new Set(Object.keys(GAMES)))
})

test("every door has a way back", () => {
  for (const room of Object.keys(ROOMS) as RoomName[])
    for (const next of beyond(room)) expect(beyond(next), `${next} from ${room}`).toContain(room)
})

test.each(Object.keys(ROOMS) as RoomName[])(
  "the %s room is light and has a place for everything that happens there",
  (room) => {
    const { triangles, materials, reachX } = describeModel(`rooms/${room}`)
    expect(reachX).toBeGreaterThan(3.9) // rooms are enlarged, so that penguins look small in them
    expect(triangles).toBeLessThanOrEqual(15_000)
    for (const material of materials) expect(["body", "glow", "glass"]).toContain(material)

    const places = markedIn(room).filter((place) => !(place in GAMES)) // games are tested above
    const { order, visits, doors = [] } = ROOMS[room]!
    const planned = visits.flat()
    const residents = (["staff", "act"] satisfies Activity[]).filter((each) => places.includes(each))
    const glides = planned.some((activity) => activityEntry(activity).glide)
    const needed = new Set([
      "aisle",
      ...(doors.length > 0 ? ["door"] : []),
      ...(glides ? ["start"] : []),
      ...planned,
      ...residents,
    ])
    expect(new Set(places)).toEqual(needed) // nothing is missing, and nothing is marked in vain
    expect(places.filter((place) => place === "door")).toHaveLength(doors.length)
    expect(order !== undefined).toBe(planned.includes("order"))
  },
)
