import * as THREE from "three"
import { expect, test } from "vitest"
import { loadRoom } from "../../src/render/assets"
import { Bits } from "../../src/render/held"
import { addMoving, MIRROR_BALL, type Moving, type MovingName } from "../../src/render/moving"
import { movePieces } from "../../src/render/roomParts"
import { GREEN } from "../../src/sim/pets"
import { type RoomName, ROOMS } from "../../src/sim/rooms"
import { Visitors } from "../../src/sim/visitors"
import { farTo, loadFromDisk, solidsOf, surfaceOf, trianglesOf } from "./glb"

loadFromDisk()

interface Piece {
  form: string
  at: THREE.Vector3
  size: THREE.Vector3
  /** Which way its top points. */
  up: THREE.Vector3
  color: number
}

/** What a room has of something that moves by itself, and all pieces that are drawn of that after so many seconds. */
async function movingIn(room: RoomName, what: MovingName) {
  const marks = (await loadRoom(room)).moving.filter((each) => each.what === what)
  const piecesAt = (time: number): Piece[] => {
    const bits = new Bits(200)
    addMoving(bits, marks, time)
    return bits.meshes.flatMap((mesh) =>
      Array.from({ length: mesh.count }, (_, i) => {
        const [matrix, color] = [new THREE.Matrix4(), new THREE.Color()]
        mesh.getMatrixAt(i, matrix)
        mesh.getColorAt(i, color)
        const at = new THREE.Vector3().setFromMatrixPosition(matrix)
        const size = new THREE.Vector3().setFromMatrixScale(matrix)
        const up = new THREE.Vector3().setFromMatrixColumn(matrix, 1).normalize()
        return { form: mesh.geometry.type, at, size, up, color: color.getHex() }
      }),
    )
  }
  return { marks, piecesAt }
}

/** The times of so many seconds, a sixtieth apart. */
const during = (seconds: number) => Array.from({ length: seconds * 60 }, (_, i) => i / 60)
const farthest = (from: Piece[], to: Piece[]) => Math.max(...from.map(({ at }, i) => at.distanceTo(to[i]!.at)))
const numbers = (pieces: Piece[]) => pieces.map(({ color }) => color).join()

test.each([
  ["nightClub", 12],
  ["danceLounge", 4],
  ["lighthouse", 13],
  ["spa", 4],
  ["rooftop", 4],
] as const)("in the %s room, all %i cones of the loudspeakers swell a little twice a second", async (room, count) => {
  const { marks, piecesAt } = await movingIn(room, "loudspeaker")
  expect(marks).toHaveLength(count)
  const isSolid = solidsOf(`rooms/${room}`)
  for (const { at, up } of piecesAt(0)) {
    expect(Math.abs(up.y)).toBeLessThan(0.2) // it faces the room
    expect(isSolid(at.addScaledVector(up, -0.03).toArray())).toBe(true) // on the front of its box
  }
  for (const [i, { size }] of marks.entries()) {
    const swells = during(3).map((time) => piecesAt(time)[i]!.size.x / size - 1)
    expect(swells[0]).toBeCloseTo(0)
    expect(Math.min(...swells)).toBeGreaterThan(-0.001)
    expect(Math.max(...swells)).toBeCloseTo(0.09, 2)
    expect(swells.filter((swell, k) => swell > 0.05 && swells[k - 1]! <= 0.05)).toHaveLength(6)
  }
})

test("on the Igloo's television, a penguin slips just as those before it laugh, and never jumps where one sees it", async () => {
  const { marks, piecesAt } = await movingIn("igloo", "cartoon")
  const { y, size } = marks[0]!
  /** How high its body is on the screen, from the lower edge to the upper one, and how much taller than wide. */
  const body = (time: number) => piecesAt(time).find(({ color }) => color === 0x3a62c8)!
  const hero = (time: number) => ({
    high: (body(time).at.y - y) / size + 0.5,
    upright: body(time).size.z / body(time).size.x,
  })
  for (const time of [0, 3, 7, 12, 19]) expect(hero(time).upright).toBeGreaterThan(1.2)
  for (const time of [8.5, 10, 10.7, 22]) expect(hero(time).upright).toBeLessThan(0.8)
  for (const time of during(12)) expect(Math.abs(hero(time).high - 0.4)).toBeLessThan(0.35)
  const isCovered = (time: number) =>
    piecesAt(time).some(({ color, size: { x } }) => color === 0x7d45b5 && x > 1.7 * size)
  const jumps = during(24).filter((time) => farthest([body(time)], [body(time + 1 / 60)]) > 0.1 * size)
  expect(jumps).toHaveLength(2) // where it begins again
  expect(jumps.every(isCovered)).toBe(true)
})

test("the blobs in the Igloo's lava lamp rise and sink all the time, never jump, and stay in its glass", async () => {
  const { marks, piecesAt } = await movingIn("igloo", "lavaLamp")
  const { y, size } = marks[0]!
  const blobs = during(60).map((time) => piecesAt(time))
  const ends = blobs.flatMap((all) => all.flatMap(({ at, size: { y: tall } }) => [at.y - tall / 2, at.y + tall / 2]))
  expect(Math.min(...ends)).toBeGreaterThan(y - 0.05 * size)
  expect(Math.max(...ends)).toBeLessThan(y + 1.05 * size)
  for (const [i, all] of blobs.slice(1).entries()) {
    const moved = farthest(blobs[i]!, all)
    expect(moved).toBeGreaterThan(0)
    expect(moved).toBeLessThan(0.01 * size)
  }
})

test("the light of the Igloo's ball of mirrors is on the floor, and turns as the ball does", async () => {
  const { marks, piecesAt } = await movingIn("igloo", "mirrorLight")
  const { x, z } = marks[0]!
  const angles = (time: number) => piecesAt(time).map(({ at }) => Math.atan2(at.x - x, at.z - z))
  for (const { at } of piecesAt(3)) expect(Math.abs(at.y - 0.035)).toBeLessThan(0.01)
  const turned = angles(1).map((angle, i) => (angle - angles(0)[i]! + 2 * Math.PI) % (2 * Math.PI))
  for (const angle of turned) expect(angle).toBeCloseTo(MIRROR_BALL, 3)
  const { pieces, plan } = await loadRoom("igloo")
  movePieces("igloo", pieces, 1, new Visitors(plan, ROOMS.igloo!))
  expect(pieces.mirrorBall!.rotation.y).toBeCloseTo(MIRROR_BALL, 3)
})

test("the Ski Lodge's fire never holds still, never jumps, and stays in its fireplace", async () => {
  const { marks, piecesAt } = await movingIn("skiLodge", "fire")
  expect(marks).toHaveLength(1)
  const { x, y, z, size } = marks[0]!
  const tops = during(10).map(
    (time) =>
      Math.max(
        ...piecesAt(time)
          .slice(0, 9)
          .map((flame) => flame.size.y),
      ) / size,
  )
  expect(Math.max(...tops) - Math.min(...tops)).toBeGreaterThan(0.4)
  for (let k = 30; k < tops.length; k++) expect(new Set(tops.slice(k - 30, k)).size).toBeGreaterThan(20)
  expect(Math.max(...tops.slice(1).map((top, k) => Math.abs(top - tops[k]!)))).toBeLessThan(0.06)
  for (const flame of during(10).flatMap(piecesAt)) {
    expect(Math.hypot(flame.at.x - x, flame.at.z - z)).toBeLessThan(0.35 * size)
    expect(flame.at.y + flame.size.y - y).toBeLessThan(0.5 * 1.55) // the top of its arch
  }
})

test("the coals in the Pizza Parlor's ovens glow up and fade, each in its own time, and sparks rise from them", async () => {
  const { marks, piecesAt } = await movingIn("pizzaParlor", "embers")
  expect(marks).toHaveLength(2)
  const pictures = during(8).map(piecesAt)
  const coals = pictures[0]!.flatMap(({ at }, i) => (pictures.every((all) => all[i]!.at.equals(at)) ? [i] : []))
  expect(coals.length).toBeGreaterThan(20)
  for (const i of coals) expect(new Set(pictures.map((all) => all[i]!.color)).size).toBeGreaterThan(10)
  const { y, size } = marks.toSorted((a, b) => b.y - a.y)[0]!
  expect(Math.max(...pictures.flat().map(({ at }) => at.y))).toBeGreaterThan(y + 0.6 * size)
})

test("steam rises from the Coffee Shop's machine all the time, never jumps, and is gone at the top", async () => {
  const { marks, piecesAt } = await movingIn("coffeeShop", "steam")
  const { x, y, z, size } = marks[0]!
  expect(surfaceOf(trianglesOf("rooms/coffeeShop"))([x, y, z], 0.1)).toBeGreaterThan(y - 0.4) // the machine is right there
  for (const time of during(6)) {
    const [now, later] = [piecesAt(time), piecesAt(time + 1 / 60)]
    expect(now.length).toBeGreaterThan(5)
    for (const { at, size: wide } of now) {
      expect(Math.hypot(at.x - x, at.z - z)).toBeLessThan(0.3 * size)
      // What is large enough to be seen is a little higher a moment later.
      const next = later.map((each) => each.at).toSorted((a, b) => a.distanceTo(at) - b.distanceTo(at))[0]!
      expect(wide.x < 0.05 * size || (next.distanceTo(at) < 0.03 * size && next.y > at.y)).toBe(true)
      expect(at.y < y + 0.97 * size || wide.x < 0.03 * size).toBe(true)
    }
  }
})

test("bubbles rise from all the foam in the Spa, never jump, and are gone before they get far", async () => {
  const { marks, piecesAt } = await movingIn("spa", "suds")
  expect(marks).toHaveLength(3)
  const surface = surfaceOf(trianglesOf("rooms/spa"))
  for (const { x, y, z } of marks) expect(Math.abs(surface([x, y, z], 0.3) - y)).toBeLessThan(0.15) // the foam is there
  for (const time of during(6)) {
    const [now, later] = [piecesAt(time), piecesAt(time + 1 / 60)]
    const balls = now.filter(({ form }) => form === "SphereGeometry")
    for (const { at } of now) expect(balls.some((ball) => ball.at.distanceTo(at) <= ball.size.x / 2)).toBe(true) // light, too
    for (const { x, y, z, size } of marks) {
      const its = now.flatMap(({ at }, i) => (Math.hypot(at.x - x, at.z - z) < 0.5 * size ? [i] : []))
      expect(its.length).toBeGreaterThan(5)
      for (const i of its) {
        const [{ at, size: wide }, next] = [now[i]!, later[i]!]
        expect(at.y - y).toBeLessThan(size)
        expect(next.at.y > at.y || Math.max(wide.x, next.size.x) < 0.02 * size).toBe(true)
        expect(next.at.distanceTo(at) < 0.02 * size || wide.x < 0.02 * size).toBe(true)
      }
    }
  }
})

test.each([
  { from: "the pet in the Hotel", room: "hotel", what: "spout" },
  { from: "the fish in the Command Room", room: "commandRoom", what: "trickle" },
] as const)(
  "water runs from the mouth of $from into the water below, in one jet, and rings widen where it lands",
  async ({ room, what }) => {
    const { marks, piecesAt } = await movingIn(room, what)
    expect(marks).toHaveLength(1)
    const { x, y, z } = marks[0]!
    const surface = surfaceOf(trianglesOf(`rooms/${room}`))
    for (const time of during(3)) {
      const pieces = piecesAt(time)
      const jet = pieces.filter(({ form }) => form === "CylinderGeometry")
      const ends = jet.map(({ at, up, size }) => at.clone().addScaledVector(up, size.y))
      expect(jet[0]!.at.distanceTo(new THREE.Vector3(x, y, z))).toBeLessThan(0.01)
      for (const [i, { at }] of jet.slice(1).entries()) expect(at.distanceTo(ends[i]!)).toBeLessThan(0.03)
      const lands = ends.at(-1)!
      const water = surface([lands.x, lands.y + 0.1, lands.z], 0.3)
      expect(Math.abs(lands.y - water)).toBeLessThan(0.05)
      // The rings lie on the water, or go on out of sight in what stands in it.
      for (const { at } of pieces.filter(({ form }) => form === "BoxGeometry"))
        expect(at.y - surface([at.x, at.y + 0.1, at.z], 0.3)).toBeLessThan(0.03)
    }
    const [now, later] = [piecesAt(1), piecesAt(1 + 1 / 60)]
    expect(numbers(now)).not.toBe(numbers(later)) // light runs down it
    // Drops splash there, and rings widen.
    expect(now.some(({ form }) => form === "SphereGeometry")).toBe(true)
    const widest = [0.1, 1, 2].map((time) => {
      const ring = piecesAt(time)
        .filter(({ form }) => form === "BoxGeometry")
        .slice(0, 14)
      return new THREE.Box3().setFromPoints(ring.map(({ at }) => at)).getSize(new THREE.Vector3()).x
    })
    expect(widest[1]! / widest[0]!).toBeGreaterThan(1.5)
    expect(widest[2]! / widest[1]!).toBeGreaterThan(1.3)
  },
)

test("the Night Club's neon penguin takes one of four steps on each beat, on its sign", async () => {
  const { marks, piecesAt } = await movingIn("nightClub", "neonDancer")
  expect(marks).toHaveLength(1)
  const { x, y, z } = marks[0]!
  const steps = during(12).map((time) =>
    piecesAt(time)
      .map(({ at }) =>
        at
          .toArray()
          .map((each) => each.toFixed(3))
          .join(),
      )
      .join(";"),
  )
  expect(new Set(steps).size).toBe(4)
  const changes = steps.flatMap((step, k) => (k > 0 && step !== steps[k - 1] ? [k / 60] : []))
  expect(changes.length).toBeGreaterThan(15)
  expect(Math.min(...changes.slice(1).map((time, k) => time - changes[k]!))).toBeGreaterThan(0.6)
  const far = during(12).map((time) =>
    Math.max(...piecesAt(time).map(({ at }) => at.distanceTo(new THREE.Vector3(x, y, z)))),
  )
  expect(Math.max(...far)).toBeLessThan(0.41) // on the sign
  expect(Math.min(...far)).toBeGreaterThan(0.25)
})

test("a green pet bounces on the right loudspeaker of the Night Club all the time", async () => {
  const visitors = new Visitors((await loadRoom("nightClub")).plan, ROOMS.nightClub!)
  const [pet] = [...visitors.residents.values()]
  expect(pet!.color).toBe(GREEN)
  expect(pet!.x).toBeGreaterThan(0)
  // At Christmas, there is snow on the other ones.
  const top = surfaceOf(["rooms/nightClub", "holiday/rooms/nightClub"].flatMap((name) => trianglesOf(name)))(
    [pet!.x, pet!.y, pet!.z],
    0.2,
  )
  expect(Math.abs(pet!.y - top)).toBeLessThan(0.02)
  expect(top).toBeGreaterThan(1)
  const from = pet!.hops
  for (let k = 0; k < 600; k++) visitors.advance(1 / 60)
  expect(pet!.hops - from).toBeGreaterThan(15)
})

test("the window in the Dance Lounge's floor is open down to a dance floor, where tiles change and dancers move", async () => {
  const { marks, piecesAt } = await movingIn("danceLounge", "danceFloor")
  expect(marks).toHaveLength(1)
  const { x, y, z } = marks[0]!
  const body = surfaceOf(trianglesOf("rooms/danceLounge").filter((each) => each.some(([, up]) => up < 0.012 * 1.55)))
  for (const [right, ahead] of [
    [0, 0],
    [0.75, 0],
    [-0.75, 0],
    [0, 0.5],
    [0, -0.5],
  ] as const)
    // prettier-ignore
    expect(body([x + right, 0, z + ahead], 0.01)).toBeCloseTo(y, 1)
  expect(y).toBeLessThan(-0.2)

  const split = (time: number) => {
    const all = piecesAt(time)
    return {
      tiles: all.filter(({ form }) => form === "BoxGeometry"),
      dancers: all.filter(({ form }) => form !== "BoxGeometry"),
    }
  }
  const pictures = during(8).map(split)
  const colors = pictures.map(({ tiles }) => numbers(tiles))
  const changes = colors.flatMap((each, k) => (k > 0 && each !== colors[k - 1] ? [k / 60] : []))
  expect(changes.length).toBeGreaterThan(9)
  expect(Math.min(...changes.slice(1).map((time, k) => time - changes[k]!))).toBeGreaterThan(0.6)
  for (const { dancers } of pictures) {
    for (const { at, size } of dancers) {
      expect(at.y + size.y / 2).toBeLessThan(0) // under the glass
      expect(Math.max(Math.abs(at.x - x), Math.abs(at.z - z))).toBeLessThan(0.86 * 1.55) // inside what is seen of the room
    }
  }
  const moved = pictures.map(({ dancers }) => farthest(dancers, pictures[0]!.dancers))
  expect(Math.max(...moved)).toBeGreaterThan(0.1)
  expect(Math.max(...pictures.slice(1).map(({ dancers }, k) => farthest(dancers, pictures[k]!.dancers)))).toBeLessThan(
    0.03,
  )
})

test("the three games at the machines of the Dance Lounge play by themselves, on their screens, and no enemy pops up", async () => {
  for (const what of ["gearsGame", "iceGame", "rocketGame"] as const) {
    const { marks, piecesAt } = await movingIn("danceLounge", what)
    expect(marks, what).toHaveLength(1)
    const { x, y, z, size } = marks[0]!
    const pictures = during(12).map(piecesAt)
    for (const { at } of pictures.flat())
      expect(at.distanceTo(new THREE.Vector3(x, y, z)), what).toBeLessThan(0.56 * size)
    const looks = pictures.map((pieces) => pieces.map(({ at, up, color }) => [...at, ...up, color].join()).join())
    for (let k = 90; k < looks.length; k += 90) expect(looks[k], what).not.toBe(looks[k - 90])
    if (what !== "rocketGame") continue
    const enemy = pictures.map((pieces) => pieces.find(({ color }) => color === 0x58c878)?.size.x ?? 0)
    expect(Math.max(...enemy)).toBeGreaterThan(0.1 * size)
    for (const [k, wide] of enemy.slice(1).entries()) expect(wide - enemy[k]!, what).toBeLessThan(0.05 * size)
  }
})

test("the windows of the Underground Pool look into the sea, where a crab and a fish pass all three, with bubbles", async () => {
  const { marks, piecesAt } = await movingIn("undergroundPool", "seaLife")
  expect(marks).toHaveLength(1)
  const { plan, model } = await loadRoom("undergroundPool")
  const mesh = new THREE.Mesh(model.geometry, model.materials)
  /** How far back the room goes, seen from before the back wall at eye level. */
  const depthAt = (x: number) => {
    const hits = new THREE.Raycaster(new THREE.Vector3(x, 1.55, -2.5), new THREE.Vector3(0, 0, -1)).intersectObject(
      mesh,
    )
    return hits.find(({ face }) => !model.materials[face!.materialIndex]!.transparent)!.point.z
  }
  const wall = -2.2 * 1.55
  const windows = plan.spots.filter(({ activity }) => activity === "browse").map(({ x }) => x)
  expect(windows).toHaveLength(3)
  const back = Math.max(...windows.map(depthAt))
  expect(back).toBeLessThan(wall - 0.6)
  for (const x of [0.6, -0.6].map((aside) => windows[1]! + aside * 1.55))
    expect(depthAt(x)).toBeGreaterThan(wall - 0.05)

  /** By the color of its body: where the middle of that is, at each moment at which it is there. */
  const colors = { crab: 0xd8222a, fish: 0xf4bd2a }
  const pictures = during(110).map((time) => {
    const pieces = piecesAt(time)
    for (const { at, size } of pieces) {
      expect(at.z + size.z / 2).toBeLessThan(wall - 0.1) // behind the glass
      expect(at.z - size.z / 2).toBeGreaterThan(back)
    }
    const [who, body = []] = Object.entries(colors)
      .map(([name, color]) => [name, pieces.filter((each) => each.color === color)] as const)
      .find(([, found]) => found.length > 0) ?? ["nobody"]
    const middle = (axis: "x" | "y") => body.reduce((sum, { at }) => sum + at[axis] / body.length, 0)
    return { who, x: middle("x") - marks[0]!.x, isHigh: middle("y") > marks[0]!.y, isEmpty: pieces.length === 0 }
  })
  const apart = windows[1]! - windows[0]!
  const pairs = pictures.slice(1).map((next, i) => [pictures[i]!, next] as const)
  const steps = pairs.filter(([a, b]) => a.who === b.who).map(([a, b]) => Math.abs(a.x - b.x))
  expect(Math.max(...steps)).toBeLessThan(0.03)
  // It comes and goes out of sight, beside the windows.
  const ends = pairs.filter(([a, b]) => a.who !== b.who).flat()
  const from = ends.filter(({ who }) => who !== "nobody").map(({ x }) => Math.abs(x))
  expect(Math.min(...from)).toBeGreaterThan(1.6 * apart)
  const bubbles = during(110).flatMap((time) => piecesAt(time).filter(({ color }) => color === 0xb4dcf6))
  for (const i of [-1, 0, 1])
    expect(bubbles.some(({ at }) => Math.abs(at.x - marks[0]!.x - i * apart) < apart / 2)).toBe(true)
  // Each comes twice, once high up and once low down, and there is nothing to see for a while in between.
  const seen = pictures.flatMap(({ who, x, isHigh }) =>
    [-1, 0, 1].flatMap((i) => (Math.abs(x - i * apart) < 0.05 && who !== "nobody" ? [`${who} ${i} ${isHigh}`] : [])),
  )
  expect(new Set(seen).size).toBe(12)
  const still = pictures.filter(({ isEmpty }) => isEmpty).length / pictures.length
  expect(still).toBeGreaterThan(0.3)
  expect(still).toBeLessThan(0.7)
  expect(pictures[0]).toMatchObject({ who: "crab", isEmpty: false }) // for those who see only the first picture
  expect(Math.abs(pictures[0]!.x)).toBeLessThan(0.1)
})

test("in both tanks of the Surf Shop's juice machine, slices and ice go round and bubbles rise, and nothing leaves them", async () => {
  const { marks, piecesAt } = await movingIn("surfShop", "juicer")
  expect(marks).toHaveLength(2)
  const seen = [0, 0.1].map(piecesAt) as [Piece[], Piece[]]
  expect(seen[0].length).toBeGreaterThanOrEqual(2 * 6)
  // Little by little, and most of them all the time.
  const steps = seen[0].map(({ at }, i) => at.distanceTo(seen[1][i]!.at))
  expect(steps.filter((step) => step > 0.004).length).toBeGreaterThan(seen[0].length * 0.8)
  for (const { at, size } of during(20).flatMap(piecesAt)) {
    const [{ x, y, z, size: scale }] = marks.toSorted((a, b) => Math.abs(a.x - at.x) - Math.abs(b.x - at.x)) as [
      (typeof marks)[number],
    ]
    expect(Math.hypot(at.x - x, at.z - z) + size.x / 2).toBeLessThan(0.08 * scale)
    expect(at.y).toBeGreaterThan(y)
    expect(at.y).toBeLessThan(y + 0.13 * scale)
  }
})

test("over the incense in the Dojo, smoke rises out of the bowl, and the glow goes from color to color without a flash", async () => {
  const { marks, piecesAt } = await movingIn("dojo", "incense")
  expect(marks).toHaveLength(1)
  const bowl = surfaceOf(trianglesOf("rooms/dojo"))([marks[0]!.x, marks[0]!.y, marks[0]!.z], 0.1)
  const pictures = during(30).map(piecesAt)
  const seen = new Set<string>()
  for (const [i, pieces] of pictures.entries()) {
    for (const { at } of pieces) expect(at.y).toBeGreaterThan(bowl)
    expect(Math.max(...pieces.map(({ at }) => at.y))).toBeGreaterThan(bowl + 0.6)
    const [now, before] = [pieces, pictures[Math.max(0, i - 1)]!].map((all) => new THREE.Color(all[0]!.color))
    const change = Math.max(...(["r", "g", "b"] as const).map((part) => Math.abs(now![part] - before![part])))
    expect(change).toBeLessThan(0.02)
    if (i % 420 === 60) seen.add(now!.getHexString())
  }
  expect(seen.size).toBe(3) // fire, water and snow
})

test("every graph on the screens of the Command Room moves all the time, never jumps, and is right on its screen", async () => {
  const meets = farTo(trianglesOf("rooms/commandRoom"))
  for (const [what, count, isStrip] of [
    ["barsTeal", 3, false],
    ["barsYellow", 1, false],
    ["waveTeal", 1, false],
    ["swellTeal", 1, false],
    ["waveYellow", 1, false],
    ["waveRed", 1, false],
    ["blipYellow", 1, false],
    ["levelRed", 1, true],
    ["paddles", 1, false],
  ] as const) {
    const { marks, piecesAt } = await movingIn("commandRoom", what)
    expect(marks, what).toHaveLength(count)
    const pictures = during(6).map(piecesAt)
    // The dot of a beat goes back to the left, and nothing else does.
    const steps = pictures.slice(1).map((picture, i) => farthest(picture, pictures[i]!))
    expect(what === "blipYellow" ? 0 : Math.max(...steps), what).toBeLessThan(0.02)
    const moved = [0, 60, 120, 180, 240, 300].map((i) => farthest(pictures[i]!, pictures[i + 30]!))
    expect(Math.min(...moved), what).toBeGreaterThan(0.001)
    for (const mark of marks) {
      const out = new THREE.Vector3(0, 0, 1).applyQuaternion(mark.tilt!)
      for (const { at } of pictures.filter((_, i) => i % 40 === 0).flat()) {
        const [x, y, z] = [at.x - mark.x, at.y - mark.y, at.z - mark.z]
        if (Math.hypot(x, y, z) > mark.size * 0.6) continue // it belongs to another one
        const [behind, before] = [meets(at, out.clone().negate()), meets(at, out)]
        expect(behind, what).toBeLessThan(0.03)
        expect(before, what).toBeGreaterThan(isStrip ? 0.005 : 0.2) // a strip has bars over it
      }
    }
  }
})

test("water runs down the rocks behind the Command Room's lift into the pool", async () => {
  const meets = farTo(trianglesOf("rooms/commandRoom"))
  const { marks, piecesAt } = await movingIn("commandRoom", "waterfall")
  expect(marks).toHaveLength(3)
  const [now, later] = [piecesAt(3), piecesAt(3 + 1 / 60)]
  const steps = now.flatMap(({ at, form }, i) => (form === "BoxGeometry" ? [later[i]!.at.y - at.y] : []))
  expect(steps.filter((step) => step < 0).length).toBeGreaterThan(steps.length * 0.7)
  for (const { x, y, z, size } of marks) {
    const near = during(4)
      .flatMap(piecesAt)
      .filter(({ at }) => Math.hypot(at.x - x, at.z - z) < 0.45)
    const lowest = near.reduce((a, b) => (a.at.y < b.at.y ? a : b)).at
    expect(lowest.y - (y - size)).toBeLessThan(0.1)
    expect(meets(lowest.clone().setY(y - size + 0.05), new THREE.Vector3(0, -1, 0))).toBeLessThan(0.1) // there is water
  }
})

test("snow drifts down behind a door of the Dojo, without a jump", async () => {
  const { marks, piecesAt } = await movingIn("dojo", "snowfall")
  expect(marks).toHaveLength(1)
  const [{ y, size }] = marks as [Moving]
  const pictures = during(12).map(piecesAt)
  const steps = pictures
    .slice(1)
    .flatMap((picture, i) =>
      picture.map((flake, k) => ({ size: flake.size.y, fallen: pictures[i]![k]!.at.y - flake.at.y })),
    )
  // Each begins again at the top while it is too small to be seen.
  expect(Math.max(...steps.filter(({ fallen }) => fallen < 0).map((step) => step.size))).toBeLessThan(0.002)
  expect(Math.max(...steps.map(({ fallen }) => fallen))).toBeLessThan(0.01)
  expect(Math.max(...steps.map(({ fallen }) => fallen))).toBeGreaterThan(0.001) // it does fall
  const heights = pictures.flat().map(({ at }) => at.y - y)
  expect(Math.min(...heights)).toBeGreaterThanOrEqual(0)
  expect(Math.max(...heights)).toBeLessThanOrEqual(size)
})

test("in the old game on the guard's screen, a paddle is there each time the ball comes", async () => {
  const { marks, piecesAt } = await movingIn("commandRoom", "paddles")
  const { size } = marks[0]!
  let hits = 0
  for (const pieces of during(20).map(piecesAt)) {
    const [ball, ...paddles] = pieces.slice(-3)
    const near = paddles.find(({ at }) => Math.hypot(at.x - ball!.at.x, at.z - ball!.at.z) < size * 0.06)
    if (!near) continue
    hits++
    expect(Math.abs(near.at.y - ball!.at.y)).toBeLessThan(size * 0.12)
  }
  expect(hits).toBeGreaterThan(10)
})

test("in the Cave Mine, dust sinks through the light and glitters, none of it outside", async () => {
  const { marks, piecesAt } = await movingIn("caveMine", "glitter")
  expect(marks).toHaveLength(1)
  const { x, y, z, size } = marks[0]!
  for (const { at } of piecesAt(0)) {
    expect(at.y).toBeGreaterThan(y - 0.05)
    expect(at.distanceTo(new THREE.Vector3(x, y, z))).toBeLessThan(size * 1.1)
  }
  const [before, after] = [piecesAt(0), piecesAt(0.5)]
  expect(after.filter(({ at }, i) => at.y < before[i]!.at.y).length).toBeGreaterThan(before.length * 0.9)
  const widths = during(4).map((time) => piecesAt(time)[0]!.size.x)
  expect(Math.min(...widths)).toBeLessThan(Math.max(...widths) * 0.4)
})
