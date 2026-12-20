import { readFileSync } from "node:fs"
import { expect, test } from "vitest"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { type Activity, activityEntry, type RoomName, ROOMS } from "../../src/sim/rooms"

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

test.each(OBJECT_TYPES)("the %s model fits its tiles, stands on the ground and stays light", (type) => {
  const { kind, width, depth } = catalogEntry(type)
  const model = describeModel(type)
  expect(model.reachX).toBeLessThanOrEqual(width / 2 + 0.005)
  expect(model.reachZ).toBeLessThanOrEqual(depth / 2 + 0.005)
  expect(Math.abs(model.bottom)).toBeLessThan(0.05)
  expect(model.triangles).toBeLessThanOrEqual(kind === "building" ? 4400 : 470)
  for (const material of model.materials) expect(["body", "glow"]).toContain(material)
})

test("the penguin has feathers that take its color, and limbs that can move", () => {
  const { materials, nodes } = describeModel("penguin")
  expect(materials).toContain("tint")
  expect(nodes.toSorted()).toEqual(["leftFlipper", "leftFoot", "penguin", "rightFlipper", "rightFoot"])
})

test("every building has a room, and every door leads to a room with a way back", () => {
  const buildings = OBJECT_TYPES.filter((type) => catalogEntry(type).kind === "building")
  const withDoors = buildings.filter((type) => ROOMS[type]!.door)
  const behindDoors = withDoors.map((type) => ROOMS[type]!.door!.to)
  expect(Object.keys(ROOMS).toSorted()).toEqual([...buildings, ...behindDoors].toSorted())
  expect(behindDoors.map((room) => ROOMS[room]!.door!.to)).toEqual(withDoors)
})

test.each(Object.keys(ROOMS) as RoomName[])(
  "the %s room is light and has a place for everything that happens there",
  (room) => {
    const { triangles, materials, nodes, reachX } = describeModel(`rooms/${room}`)
    expect(reachX).toBeGreaterThan(3.9) // rooms are enlarged, so that penguins look small in them
    expect(triangles).toBeLessThanOrEqual(15_000)
    for (const material of materials) expect(["body", "glow"]).toContain(material)

    const places = nodes.flatMap((node) => node.match(/^([a-z]+)-\d+$/)?.[1] ?? [])
    const { order, visits, door } = ROOMS[room]!
    const planned = visits.flat()
    const residents = (["staff", "act"] satisfies Activity[]).filter((each) => places.includes(each))
    const glides = planned.some((activity) => activityEntry(activity).glide)
    const needed = new Set(["aisle", ...(door ? ["door"] : []), ...(glides ? ["start"] : []), ...planned, ...residents])
    expect(new Set(places)).toEqual(needed) // nothing is missing, and nothing is marked in vain
    expect(order !== undefined).toBe(planned.includes("order"))
  },
)
