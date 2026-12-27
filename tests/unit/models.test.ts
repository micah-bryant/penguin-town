import { existsSync, globSync, readdirSync, readFileSync } from "node:fs"
import * as THREE from "three"
import { expect, test } from "vitest"
import { catalogEntry, THING_TYPES, type ThingType } from "../../src/sim/catalog"
import { SEA_LEVEL } from "../../src/sim/coast"
import { type Activity, activityEntry, GAMES, type RoomName, ROOMS } from "../../src/sim/rooms"
import { type Point, readGlb, trianglesOf } from "./glb"
import { isMoving } from "../../src/render/moving"
import { OTHER_MARKS } from "../../src/sim/visitors"

/** Reads the description at the start of a .glb file. */
function describeModel(name: string) {
  const { accessors, materials, meshes, nodes } = readGlb(name).gltf
  const parts = meshes.flatMap((mesh) => mesh.primitives)
  const corners = parts.map((part) => accessors[part.attributes.POSITION]!)
  const edge = (axis: number, side: "min" | "max") => Math[side](...corners.map((corner) => corner[side]![axis]!))
  return {
    triangles: parts.reduce((sum, part) => sum + accessors[part.indices]!.count / 3, 0),
    nodes: nodes.map((node) => node.name),
    joints: nodes.map((node) => node.translation),
    materials: parts.map((part) => materials[part.material]!.name),
    reachX: Math.max(-edge(0, "min"), edge(0, "max")),
    reachZ: Math.max(-edge(2, "min"), edge(2, "max")),
    bottom: edge(1, "min"),
  }
}

/**
 * What penguins walk under takes less ground than its model: trees under their crowns, and at Christmas the arms of the
 * giant snowman and the eaves of the log cabin. They reach this far.
 */
const CROWNS: Partial<Record<ThingType, { width: number; depth: number }>> = {
  oakTree: { width: 2.85, depth: 2.15 },
  lighthouse: { width: 2.4, depth: 2.4 }, // its gallery, with what hangs out from that
  tallPine: { width: 1.55, depth: 1.55 },
  giantSnowman: { width: 2.3, depth: 1.75 },
  logCabin: { width: 3.8, depth: 2.8 },
}
/** Props that there are dozens of. */
const MANY = new Set(["pineTree", "lampPost", "bench"])
/** The height that a floating model reaches down to, under the water. */
const seaBottom = (type: ThingType) => SEA_LEVEL / catalogEntry(type).size - 0.25

test.each(THING_TYPES)(
  "the %s model fits its ground, stands on the ground or reaches into the sea, and stays light",
  (type) => {
    const { kind } = catalogEntry(type)
    const { width, depth } = CROWNS[type] ?? catalogEntry(type)
    const model = describeModel(type)
    expect(model.reachX).toBeLessThanOrEqual(width / 2 + 0.005)
    expect(model.reachZ).toBeLessThanOrEqual(depth / 2 + 0.005)
    // What is in the sea reaches down under the water, and what stands on the shore may.
    const inTheSea = type === "iceberg" || type === "dojoIsle"
    const lowest =
      inTheSea || ["dock", "cove", "ship", "beachRocks", "seaStack", "flatRocks"].includes(type) ? seaBottom(type) : 0
    const highest = inTheSea ? seaBottom(type) : 0
    expect(model.bottom).toBeGreaterThan(lowest - 0.05)
    expect(model.bottom).toBeLessThan(highest + 0.05)
    const most = MANY.has(type) ? 470 : { building: 4400, place: 5500, prop: 1500 }[kind]
    // The gate has two whole pets on its posts, and one looks right into the cabin.
    const more: Partial<Record<ThingType, number>> = { petGate: 2200, logCabin: 2500 }
    expect(model.triangles).toBeLessThanOrEqual(more[type] ?? most)
    for (const material of model.materials) expect(["body", "glow"]).toContain(material)
  },
)

/** The scripts of models that say how large they stand on the island, to be right about how high the sea is there. */
const SIZED = readdirSync("blender/models")
  .filter((file) => file.endsWith(".py"))
  .flatMap((file) => {
    const size = readFileSync(`blender/models/${file}`, "utf8").match(/^SIZE = ([\d.]+)$/m)?.[1]
    return size ? [[file.replace(".py", "") as ThingType, Number(size)] as const] : []
  })

test("the scripts of the models that go by it know how large those stand on the island", () => {
  expect(SIZED.length).toBeGreaterThan(3)
  for (const [type, size] of SIZED) expect(size, type).toBe(catalogEntry(type).size)
})

/** The Christmas decorations that are built, as the names of the models they decorate, such as rooms/coffeeShop. */
const DECORATED = readdirSync("src/models/holiday", { recursive: true, encoding: "utf8" })
  .filter((file) => file.endsWith(".glb"))
  .map((file) => file.replace(/\.glb$/, "").replaceAll("\\", "/"))

test("every building, place and room is decorated for Christmas", () => {
  const buildings = THING_TYPES.filter((type) => catalogEntry(type).kind !== "prop")
  const rooms = Object.keys(ROOMS).map((room) => `rooms/${room}`)
  expect(DECORATED).toEqual(expect.arrayContaining([...buildings, ...rooms, "penguin"]))
})

test.each(DECORATED)("the Christmas decoration of %s goes with a model and stays light", (name) => {
  expect(existsSync(`src/models/${name}.glb`)).toBe(true)
  const { triangles, materials, nodes } = describeModel(`holiday/${name}`)
  // There can be dozens of igloos, lamp posts, snowmen and trees, but only one of each landmark and place.
  const many = ["igloo", "lampPost", "snowman", "pineTree"].includes(name)
  const budget =
    name === "penguin" ? 1800 : name.startsWith("rooms/") ? 15_000 : many ? 300 : name === "penguinFar" ? 100 : 3000
  expect(triangles).toBeLessThanOrEqual(budget)
  for (const material of materials) expect(["body", "glow"]).toContain(material)
  // A room reads its doors and the places for penguins from names like "door_attic-1": a decoration adds none.
  expect(nodes.filter((node) => /^[a-zA-Z_]+-\d+$/.test(node))).toEqual([])
})

test.each(THING_TYPES.filter((type) => DECORATED.includes(type)))(
  "the Christmas decoration of the %s stays on the ground that is kept free for it",
  (type) => {
    const { width, depth } = CROWNS[type] ?? catalogEntry(type)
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

test("every penguin's Santa hat covers the top of its head", () => {
  const hat = piecesOf(trianglesOf("holiday/penguin", "holiday/penguin"))
  // Above the top of the lowest piece, the fur band, the head must be covered by the crown, whose open bottom the band
  // hides. Lower down, the band rings the head, sitting on it rather than floating above it.
  const band = hat.toSorted((a, b) => lowest(a) - lowest(b))[0]!
  const above = Math.max(...band.flat().map(([, up]) => up))
  // The head's corners and the middles of its faces: where the hat bends, a face can poke out between covered corners.
  const head = trianglesOf("penguin", "penguin").flatMap((triangle) => triangle.concat([middleOf(triangle)]))
  const top = head.filter(([, up]) => up > above)
  expect(top.length).toBeGreaterThan(50)
  expect(top.filter((point) => !hat.some((piece) => isInside(point, piece)))).toEqual([])
  // The band sits snug, a little into the head, so some of its corners are inside it.
  const body = trianglesOf("penguin", "penguin")
  expect(band.flat().some((point) => isInside(point, body))).toBe(true)
})

/** How high the body of a penguin reaches, without its limbs. */
const topOf = (penguin: string) =>
  Math.max(...trianglesOf(penguin, penguin).flatMap((each) => each.map(([, up]) => up)))

test("the simple penguin is as large as the whole one, moves by the same joints, and has a quarter of the faces", () => {
  const [near, far] = [describeModel("penguin"), describeModel("penguinFar")]
  expect(far.nodes.toSorted()).toEqual(near.nodes.map((node) => (node === "penguin" ? "penguinFar" : node)).toSorted())
  expect(far.materials.toSorted()).toEqual(near.materials.toSorted())
  expect(far.joints).toEqual(near.joints)
  expect(topOf("penguinFar")).toBeCloseTo(topOf("penguin"), 2)
  expect(far.reachX).toBeCloseTo(near.reachX, 2)
  expect(far.triangles).toBeLessThan(near.triangles / 4)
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
  const buildings = THING_TYPES.filter((type) => catalogEntry(type).kind === "building")
  const reached = new Set<RoomName>(buildings)
  for (const room of reached) for (const next of beyond(room)) reached.add(next)
  expect([...reached].toSorted()).toEqual(Object.keys(ROOMS).toSorted())
})

/** What a room's model marks, such as "aisle", "door" or "chess". */
const markedIn = (room: RoomName) =>
  describeModel(`rooms/${room}`).nodes.flatMap((node) => node.match(/^([a-zA-Z_]+)-\d+$/)?.[1] ?? [])

test("every game can be played somewhere, by tapping what is marked for it", () => {
  const games = new Set((Object.keys(ROOMS) as RoomName[]).flatMap(markedIn).filter((place) => place in GAMES))
  expect(games).toEqual(new Set(Object.keys(GAMES)))
})

test("every door has a way back", () => {
  for (const room of Object.keys(ROOMS) as RoomName[])
    for (const next of beyond(room)) expect(beyond(next), `${next} from ${room}`).toContain(room)
})

/** The large rooms, each close above what it has. A phone draws them all twice, for the shadows. */
const MOST_TRIANGLES: Partial<Record<RoomName, number>> = { phoneOffice: 190_000, bookRoom: 226_000 }

/** Marks for something else than an activity: a game, something that moves by itself, and what visitors.ts lists. */
const isOther = (mark: string) => mark in GAMES || isMoving(mark) || OTHER_MARKS.includes(mark.split("_")[0]!)

test.each(Object.keys(ROOMS) as RoomName[])(
  "the %s room is light and has a place for everything that happens there",
  (room) => {
    const { triangles, materials, reachX } = describeModel(`rooms/${room}`)
    expect(reachX).toBeGreaterThan(3.9) // rooms are enlarged, so that penguins look small in them
    expect(triangles).toBeLessThanOrEqual(MOST_TRIANGLES[room] ?? 150_000)
    for (const material of materials)
      expect(["body", "glow", "glass", "lamplight", "lampglass", "lampshine"]).toContain(material)

    const places = markedIn(room).filter((place) => !isOther(place)) // tested above, and in insideRooms and moving.test.ts
    const { order, visits, doors = [] } = ROOMS[room]!
    const planned = visits.flat().flatMap((each) => [each, activityEntry(each).other ?? each])
    const residents = (
      [
        "staff",
        "act",
        "snowman",
        "pianist",
        "model",
        "style",
        "shampoo",
        "lead",
        "guard",
        "jailer",
        "prisoner",
        "fisher",
        "cook",
        "barista",
        "mixer",
        "bellhop",
        "wait",
        "master",
        "teach",
        "operator",
        "typist",
        "messenger",
        "boss",
        "editor",
        "tell",
        "coach",
        "helm",
      ] satisfies Activity[]
    ).filter((each) => places.includes(each))
    const needed = new Set(["aisle", ...doors.map(({ to }) => `door_${to}`), ...planned, ...residents])
    expect(new Set(places)).toEqual(needed) // nothing is missing, and nothing is marked in vain
    expect(order !== undefined).toBe(planned.includes("order"))
  },
)

const lowest = (piece: Point[][]) => Math.min(...piece.flat().map(([, up]) => up))
const keyOf = (point: Point) => point.map((value) => value.toFixed(4)).join()
const middleOf = ([a, b, c]: Point[]): Point =>
  [0, 1, 2].map((axis) => (a![axis]! + b![axis]! + c![axis]!) / 3) as Point

/** A model's separate pieces: triangles that share a corner belong together. */
function piecesOf(triangles: Point[][]): Point[][][] {
  const leader = new Map<string, string>()
  const find = (k: string): string => (leader.get(k) === k ? k : find(leader.get(k)!))
  for (const point of triangles.flat()) if (!leader.has(keyOf(point))) leader.set(keyOf(point), keyOf(point))
  for (const [first, ...rest] of triangles)
    for (const point of rest) leader.set(find(keyOf(point)), find(keyOf(first!)))
  const pieces = new Map<string, Point[][]>()
  for (const triangle of triangles) {
    const piece = find(keyOf(triangle[0]!))
    if (pieces.has(piece)) pieces.get(piece)!.push(triangle)
    else pieces.set(piece, [triangle])
  }
  return [...pieces.values()]
}

/** Some directions for rays, all upward and none along an axis, as the models' edges often are. */
const RAYS: Point[] = [
  [0.3, 1, 0.2],
  [0.9, 0.5, 0.1],
  [-0.7, 0.6, 0.6],
  [0.1, 0.45, -0.9],
  [-0.2, 1, -0.3],
]

/**
 * Whether a point is inside a piece: a ray from inside crosses its surface an odd number of times. That holds for a
 * piece open at the bottom, such as the hat's crown (left open where the band hides it, and the web models drop faces
 * that point straight down), as long as the point is above the opening, as every ray points upward and none can leave
 * through it. A few rays vote, in case one grazes an edge or passes through a small hole.
 */
function isInside(point: Point, piece: Point[][]) {
  const odd = RAYS.filter((ray) => piece.filter((triangle) => crosses(point, ray, triangle)).length % 2 === 1)
  return odd.length > RAYS.length / 2
}

/** Whether a ray from a point crosses a triangle. */
function crosses(from: Point, direction: Point, triangle: Point[]) {
  const [a, b, c] = triangle.map((corner) => new THREE.Vector3(...corner))
  const ray = new THREE.Ray(new THREE.Vector3(...from), new THREE.Vector3(...direction))
  return ray.intersectTriangle(a!, b!, c!, false, new THREE.Vector3()) !== null
}

/** What glTF calls whole numbers of one byte with a sign. */
const BYTES = 5120

test("the numbers in all models are rounded, as blender/compact.py does, so that they download quickly", () => {
  const steps = { POSITION: 16384, NORMAL: 128, COLOR_0: 4096 } as const
  const files = readdirSync("src/models", { recursive: true, encoding: "utf8" }).filter((file) => file.endsWith(".glb"))
  expect(files.length).toBeGreaterThan(150)
  const unrounded = files.filter((file) => {
    const { gltf, data } = readGlb(file.replace(".glb", ""))
    return gltf.meshes.some(({ primitives }) =>
      primitives.some(({ attributes }) =>
        Object.entries(attributes).some(([name, i]) => {
          const { bufferView, count, type, componentType } = gltf.accessors[i]!
          if (componentType === BYTES) return false // packed normals, which are whole numbers
          const start = gltf.bufferViews[bufferView!]!.byteOffset ?? 0
          const numbers = count * (type === "VEC4" ? 4 : 3)
          for (let k = 0; k < numbers; k++)
            if ((data.readFloatLE(start + k * 4) * steps[name as keyof typeof steps]) % 1 !== 0) return true
          return false
        }),
      ),
    )
  })
  expect(unrounded).toEqual([])
})

test("the rooms are packed, as `npm run pack:rooms` does, so that they open quickly", () => {
  const rooms = globSync("src/models/**/rooms/*.glb")
  expect(rooms.length).toBeGreaterThan(50)
  expect(rooms.filter((file) => !readFileSync(file).includes("KHR_meshopt_compression"))).toEqual([])
  // A room and its Christmas decoration become one shape, which takes normals of the same kind.
  for (const file of rooms) {
    const { gltf } = readGlb(file.replace("src/models/", "").replace(".glb", ""))
    for (const { attributes } of gltf.meshes.flatMap(({ primitives }) => primitives))
      expect(gltf.accessors[attributes.NORMAL]!.componentType, file).toBe(BYTES)
  }
})
