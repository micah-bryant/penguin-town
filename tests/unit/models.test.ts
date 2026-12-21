import { existsSync, readdirSync } from "node:fs"
import { expect, test } from "vitest"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"
import { type Activity, activityEntry, GAMES, type RoomName, ROOMS } from "../../src/sim/rooms"
import { readGlb } from "./glb"

/** Reads the description at the start of a .glb file. */
function describeModel(name: string) {
  const { accessors, materials, meshes, nodes } = readGlb(name).gltf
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

/** The Christmas decorations that are built, as the names of the models they decorate, such as rooms/coffeeShop. */
const DECORATED = readdirSync("src/models/holiday", { recursive: true, encoding: "utf8" })
  .filter((file) => file.endsWith(".glb"))
  .map((file) => file.replace(/\.glb$/, "").replaceAll("\\", "/"))

test("every building, place and room is decorated for Christmas", () => {
  const buildings = OBJECT_TYPES.filter((type) => catalogEntry(type).kind !== "decoration")
  const rooms = Object.keys(ROOMS).map((room) => `rooms/${room}`)
  expect(DECORATED).toEqual(expect.arrayContaining([...buildings, ...rooms, "penguin"]))
})

test.each(DECORATED)("the Christmas decoration of %s goes with a model and stays light", (name) => {
  expect(existsSync(`src/models/${name}.glb`)).toBe(true)
  const { triangles, materials, nodes } = describeModel(`holiday/${name}`)
  // There can be dozens of igloos, lamp posts, snowmen and trees, but only one of each landmark and place.
  const many = ["igloo", "lampPost", "snowman", "pineTree"].includes(name)
  const budget = name === "penguin" ? 1800 : name.startsWith("rooms/") ? 2500 : many ? 300 : 3000
  expect(triangles).toBeLessThanOrEqual(budget)
  for (const material of materials) expect(["body", "glow"]).toContain(material)
  // A room reads its doors and the places for penguins from names like "door-1": a decoration adds none.
  expect(nodes.filter((node) => /^[a-zA-Z]+-\d+$/.test(node))).toEqual([])
})

test.each(OBJECT_TYPES.filter((type) => DECORATED.includes(type)))(
  "the Christmas decoration of the %s stays on its tiles, so it can't poke into a neighbour",
  (type) => {
    const { width, depth } = catalogEntry(type)
    const { reachX, reachZ } = describeModel(`holiday/${type}`)
    expect(reachX).toBeLessThanOrEqual(width / 2 + 0.005)
    expect(reachZ).toBeLessThanOrEqual(depth / 2 + 0.005)
  },
)

test("at Christmas every penguin has a hat, and Santa's suit moves with the body and flippers", () => {
  const { nodes } = describeModel("holiday/penguin")
  // The hat is the node named after the model. No limb has that name, so the game puts it on the body.
  expect(nodes.toSorted()).toEqual(["holiday/penguin", "santa", "santaLeftFlipper", "santaRightFlipper"])
  const { gltf } = readGlb("holiday/penguin")
  const hat = gltf.meshes[gltf.nodes.find(({ name }) => name === "holiday/penguin")!.mesh!]!
  expect(hat.primitives.reduce((sum, { indices }) => sum + gltf.accessors[indices]!.count / 3, 0)).toBeGreaterThan(100)
})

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
