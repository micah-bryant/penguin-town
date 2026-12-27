import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { loadModels, loadPenguin, loadRoom } from "../../src/render/assets"
import { CrowdLayer } from "../../src/render/crowd"
import { Bits } from "../../src/render/held"
import { POSES, STANDING } from "../../src/render/poses"
import { addRoomParts, movePieces } from "../../src/render/roomParts"
import { currentStep, type Walker } from "../../src/sim/cast"
import { beyondSnow, SEA_LEVEL } from "../../src/sim/coast"
import { HELM, LID, SPYING, steered } from "../../src/sim/pose"
import { comeDown, goAloft } from "../../src/sim/rigging"
import { ROOMS, type RoomEntry } from "../../src/sim/rooms"
import { TOWN } from "../../src/sim/town"
import { Visitors } from "../../src/sim/visitors"
import { loadFromDisk, trianglesOf } from "./glb"
import { seedChance } from "./luck"
import { drawn } from "./stage"
import { inTheWay } from "./walks"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false })) // which reads the page's address

beforeEach(() => {
  seedChance()
  loadFromDisk()
})
afterEach(() => void vi.restoreAllMocks())

/** Rooms are enlarged after they are built. The rest is as in blender/rooms/ship.py. */
const ENLARGED = 1.55
const RIM = 0.105 * ENLARGED

const isClimber = (walker: Walker) => !walker.rest && currentStep(walker)?.gait === "climb"

/** Whether somebody is on the rope ladder or has yet to go there. */
const hasToClimb = ({ outing }: Walker) =>
  outing!.hangout.steps.slice(outing!.step).some(({ gait }) => gait === "climb")

const open = async (rules: Pick<RoomEntry, "headcount" | "visits"> = ROOMS["ship"]!) => {
  const { plan, pieces } = await loadRoom("ship")
  return { plan, pieces, visitors: new Visitors(plan, { ...ROOMS.ship, ...rules }) }
}

test("the Pirate Ship floats beside the island, and its gangway ends on the snow", () => {
  const { x, z, turn, size } = TOWN.find(({ type }) => type === "ship")!
  const [sin, cos] = [Math.sin((turn * Math.PI) / 180) * size, Math.cos((turn * Math.PI) / 180) * size]
  const out = (points: number[][]) =>
    points.map(([right, , ahead]) => beyondSnow(x + cos * right! + sin * ahead!, z - sin * right! + cos * ahead!))
  const points = trianglesOf("ship").flat()
  const hull = points.filter(([, up, ahead]) => up * size < SEA_LEVEL && ahead < 0.6)
  expect(Math.min(...out(hull))).toBeGreaterThan(0.4) // where the sea starts
  const foot = points.filter(([, up, ahead]) => up * size < 0.1 && ahead > 1.1)
  expect(foot.length).toBeGreaterThan(20)
  expect(Math.max(...out(foot))).toBeLessThan(0.3)
  expect(Math.min(...out(foot))).toBeLessThan(-0.5)
})

test.each([1 / 60, 0.1, 0.25])(
  "one after the other climbs the rope ladder to the crow's nest, facing it, and comes down again, in steps of %f s",
  async (step) => {
    const { plan, visitors } = await open({ headcount: [6, 6], visits: [["crowsNest", "browse"]] })
    const [, , foot, top, , nest] = plan.rigging!
    let [ups, wasUp, most, fastest, turned] = [0, 0, 0, 0, 1]
    const last = new Map<object, THREE.Vector3>()
    const at = { x: 0, y: 0, z: 0 }
    while (visitors.clock < 400) {
      visitors.advance(step)
      const climbers = visitors.all.filter(isClimber)
      most = Math.max(most, climbers.length)
      for (const walker of visitors.all) {
        visitors.locate(walker, at)
        const now = new THREE.Vector3(at.x, at.y, at.z)
        if (climbers.includes(walker) && last.has(walker)) {
          fastest = Math.max(fastest, now.distanceTo(last.get(walker)!) / step)
          // It looks toward the mast, up and down.
          if (
            walker.fromY !== walker.toY &&
            Math.min(walker.fromY, walker.toY) >= foot!.y - 0.01 &&
            Math.max(walker.fromY, walker.toY) <= top!.y + 0.01
          )
            turned = Math.min(turned, Math.cos(walker.heading - Math.atan2(top!.x - foot!.x, top!.z - foot!.z)))
        }
        last.set(walker, now)
      }
      const up = visitors.all.filter(({ rest, toY }) => rest && Math.abs(toY - nest!.y) < 0.01).length
      if (up > wasUp) ups++
      wasUp = up
      expect(up).toBeLessThan(2)
    }
    expect(ups).toBeGreaterThan(2)
    expect(most).toBe(1)
    expect(turned).toBeGreaterThan(0.95)
    expect(fastest).toBeLessThan(3.5)
  },
)

test("whoever climbs goes over the edge of the crow's nest, and not through it, looking toward it both ways", async () => {
  const { plan } = await open()
  const points = trianglesOf("rooms/ship").flat() as [number, number, number][]
  const [top, nest] = [plan.rigging![3]!, plan.rigging!.at(-1)!]
  for (const steps of [goAloft(plan.rigging!), [nest, ...comeDown(plan.rigging!)]])
    for (const [i, to] of steps.entries()) {
      const from = steps[i - 1]
      if (!from || Math.min(from.y, to.y) < top.y) continue
      expect(inTheWay(points, from, to), `to ${JSON.stringify(to)}`).toEqual([])
      const faces = Math.atan2(to.x - from.x, to.z - from.z) + ("isBackward" in to ? Math.PI : 0)
      expect(Math.cos(faces - Math.PI)).toBeGreaterThan(0.8)
    }
})

test("whoever looks into the chest is turned to it", async () => {
  const { plan, pieces } = await open()
  const { x, z, heading } = plan.spots.find(({ activity }) => activity === "treasure")!
  const { position } = pieces.chestLid!
  expect(Math.cos(heading - Math.atan2(position.x - x, position.z - z))).toBeGreaterThan(0.95)
})

test("while somebody is up there, nobody else starts for the crow's nest", async () => {
  const { visitors } = await open({ headcount: [6, 6], visits: [["crowsNest"]] })
  while (visitors.clock < 600) {
    visitors.advance(0.1)
    expect(visitors.all.filter(({ outing }) => outing!.hangout.key.startsWith("crowsNest")).length).toBeLessThan(2)
    // Nor while that one has yet to come down.
    expect(visitors.all.filter(hasToClimb).length).toBeLessThan(2)
  }
})

test("the flippers of whoever steers stay on the rim of the wheel, and turn with it to both sides", async () => {
  const { plan, pieces, visitors } = await open()
  const limbs = await loadPenguin()
  const spot = plan.spots.find(({ activity }) => activity === "helm")!
  const hub = pieces.wheel!.position
  const [ahead, left] = [
    new THREE.Vector3(Math.sin(spot.heading), 0, Math.cos(spot.heading)),
    new THREE.Vector3(Math.cos(spot.heading), 0, -Math.sin(spot.heading)),
  ]
  const tips = (["left", "right"] as const).map((side) => {
    const { geometry, joint } = limbs.find(({ name }) => name === `${side}Flipper`)!
    const corners = geometry.getAttribute("position")
    const all = Array.from({ length: corners.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(corners, i))
    return { side, joint, tip: all.reduce((low, corner) => (corner.y < low.y ? corner : low)) }
  })
  /** How the wheel is turned, as it is drawn. */
  const turned = () => {
    const up = new THREE.Vector3(0, 1, 0).applyQuaternion(pieces.wheel!.quaternion)
    return Math.atan2(-up.dot(left), up.y)
  }
  const seen: number[] = []
  while (visitors.clock < HELM.lasts) {
    visitors.advance(0.25)
    movePieces("ship", pieces, visitors.clock, visitors)
    const time = visitors.all.find(({ rest }) => rest?.pose === "helm")!.rest!.time
    seen.push(turned())
    expect(turned()).toBeCloseTo(steered(time), 5)
    const stance = { ...STANDING }
    POSES.helm(time, stance)
    for (const { side, joint, tip } of tips) {
      const [forward, out] = [stance[`${side}Forward`], stance[`${side}Out`]]
      const at = tip
        .clone()
        .applyEuler(new THREE.Euler(-forward, 0, side === "left" ? out : -out, "YXZ"))
        .add(joint)
      at.applyEuler(new THREE.Euler(stance.bow, stance.turn, 0, "YXZ")).applyAxisAngle(
        new THREE.Vector3(0, 1, 0),
        spot.heading,
      )
      at.add(new THREE.Vector3(spot.x, spot.y, spot.z)).sub(hub)
      const [across, up] = [at.dot(left), at.y]
      const where = `${side} at ${time.toFixed(1)}`
      expect(Math.abs(at.dot(ahead)), where).toBeLessThan(0.07)
      expect(Math.abs(Math.hypot(across, up) - RIM), where).toBeLessThan(0.05)
      expect(Math.sign(across), where).toBe(side === "left" ? 1 : -1)
      // It goes up and down as far as that side of the rim does.
      const angle = Math.atan2(up, Math.abs(across))
      expect(Math.abs(angle - (side === "left" ? 1 : -1) * turned()), where).toBeLessThan(0.45)
    }
  }
  expect(Math.max(...seen)).toBeGreaterThan(0.4)
  expect(Math.min(...seen)).toBeLessThan(-0.4)
})

test("the chest opens for whoever looks in, shines while it is open, and is closed before that one goes", async () => {
  const { pieces, visitors } = await open({ headcount: [4, 4], visits: [["treasure"]] })
  const bits = new Bits(300)
  let [widest, ajar, lowest] = [0, 0, 1]
  const drawnThen = new Set<string>()
  const lid = pieces.chestLid!
  while (visitors.clock < 200) {
    visitors.advance(0.1)
    movePieces("ship", pieces, visitors.clock, visitors)
    const time = visitors.all.find(({ rest, outing }) => rest && outing!.hangout.key.startsWith("treasure "))?.rest!
      .time
    const angle = 2 * Math.acos(Math.min(1, Math.abs(lid.quaternion.w)))
    if (time === undefined || time < LID.opens || time > LID.closed) ajar = Math.max(ajar, angle)
    widest = Math.max(widest, angle)
    bits.clear()
    addRoomParts(bits, "ship", visitors.clock, visitors)
    // The shine of the gold is one more thing drawn.
    drawnThen.add(`${angle > 0.034} ${bits.meshes.reduce((sum, { count }) => sum + count, 0)}`)
    if (angle > 1.5) {
      // Its front edge is above and behind the hinge.
      const front = new THREE.Vector3(0, 0, 1).applyAxisAngle(new THREE.Vector3(0, 1, 0), (-38 * Math.PI) / 180)
      lowest = Math.min(lowest, front.applyQuaternion(lid.quaternion).y)
    }
  }
  expect(widest).toBeGreaterThan(1.6)
  expect(ajar).toBeCloseTo(0)
  expect(lowest).toBeGreaterThan(0.9)
  const [closed, open_] = ["false", "true"].map((is) => [...drawnThen].filter((each) => each.startsWith(is)))
  expect([closed!.length, open_!.length]).toEqual([1, 1])
  expect(Number(open_![0]!.split(" ")[1])).toBe(Number(closed![0]!.split(" ")[1]) + 1)
})

test("the flag, the sail, a rope ladder, the sea and its foam move by themselves, and nothing else does", async () => {
  const { pieces, visitors } = await open()
  const [first, least, most] = [new Map<string, string>(), new Map<string, number>(), new Map<string, number>()]
  const moved = new Set<string>()
  for (let time = 0; time < 30; time += 0.05) {
    movePieces("ship", pieces, time, { ...visitors, all: [] } as never)
    const end = pieces.flag0!.position.clone()
    for (let k = 0; pieces[`flag${k}`]; k++) {
      // Each strip starts where the one before it ends.
      const { position, rotation } = pieces[`flag${k}`]!
      expect(position.distanceTo(end.setY(position.y))).toBeLessThan(0.001)
      end
        .set(-0.1 * ENLARGED, 0, 0)
        .applyEuler(rotation)
        .add(position)
    }
    const flutter = pieces.flag9!.position.z
    least.set("flag", Math.min(least.get("flag") ?? Infinity, flutter))
    most.set("flag", Math.max(most.get("flag") ?? -Infinity, flutter))
    for (const [name, { position, quaternion, scale }] of Object.entries(pieces)) {
      const now = [...position, ...quaternion, ...scale].map((each) => (each as number).toFixed(4)).join()
      if (!first.has(name)) first.set(name, now)
      else if (first.get(name) !== now) moved.add(name.replace(/\d$/, ""))
    }
  }
  expect([...moved].toSorted()).toEqual(["flag", "foam", "sail", "shroud", "wavesA", "wavesB"])
  expect(most.get("flag")! - least.get("flag")!).toBeGreaterThan(0.15)
})

test("the spyglass comes out only up there, and never jumps", async () => {
  const { visitors, plan } = await open({ headcount: [2, 2], visits: [["crowsNest"]] })
  const pets = await loadModels(["pet", "petGrumpy", "petToothy"])
  const crowd = new CrowdLayer(await loadPenguin(), pets, { penguins: 20, pets: 1, bits: 200 })
  const color = new THREE.Color()
  let last: THREE.Vector3 | undefined
  let [shown, farthest, lowest] = [0, 0, Infinity]
  while (visitors.clock < 200) {
    visitors.advance(1 / 60)
    crowd.clear()
    crowd.draw(visitors, 1 / 60)
    const glass = crowd.bits.meshes.flatMap((mesh) =>
      drawn(mesh).filter((_, i) => (mesh.getColorAt(i, color), color.getHex() === 0x4a4856)),
    )[0]
    if (glass) {
      shown++
      lowest = Math.min(lowest, glass.y)
      if (last) farthest = Math.max(farthest, glass.distanceTo(last) * 60)
    }
    last = glass
  }
  expect(shown).toBeGreaterThan((SPYING.lasts - 2) * 60)
  expect(farthest).toBeLessThan(1.5)
  expect(lowest).toBeGreaterThan(plan.rigging!.at(-1)!.y)
})

test("the crew wears tricorns and bandanas, and the puddle dries while one mops", async () => {
  const { visitors } = await open()
  const worn = new Set<string>()
  const bits = new Bits(300)
  const [sizes, mops] = [new Set<string>(), new Set<string>()]
  while (visitors.clock < 600) {
    visitors.advance(0.5)
    for (const { outing } of visitors.all) if (outing!.hangout.wears) worn.add(outing!.hangout.wears)
    bits.clear()
    addRoomParts(bits, "ship", visitors.clock, visitors)
    const puddle = bits.meshes.flatMap((mesh) => {
      const matrix = new THREE.Matrix4()
      if (mesh.count === 0) return []
      mesh.getMatrixAt(0, matrix)
      return [new THREE.Vector3().setFromMatrixScale(matrix)]
    })
    sizes.add(puddle.map(({ x }) => x.toFixed(2)).join())
    // Its threads are the only balls of that color.
    const color = new THREE.Color()
    for (const mesh of bits.meshes)
      for (const [i, { x, z }] of drawn(mesh).entries())
        if ((mesh.getColorAt(i, color), color.getHex() === 0xe8e4d8)) mops.add(`${x.toFixed(1)} ${z.toFixed(1)}`)
  }
  expect([...worn].toSorted()).toEqual(["bandana", "tricorn"])
  expect(sizes.size).toBeGreaterThan(20)
  expect(mops.size).toBeGreaterThan(5)
})
