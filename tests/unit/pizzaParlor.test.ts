import * as THREE from "three"
import { afterEach, beforeEach, expect, test, vi } from "vitest"
import { loadModels, loadPenguin, loadRoom } from "../../src/render/assets"
import { CrowdLayer } from "../../src/render/crowd"
import { Bits } from "../../src/render/held"
import { addRoomParts } from "../../src/render/roomParts"
import { currentStep } from "../../src/sim/cast"
import { COOKING, READY, REACH } from "../../src/sim/pose"
import { ROOMS } from "../../src/sim/rooms"
import { APPLAUSE, SONG, Visitors } from "../../src/sim/visitors"
import { loadFromDisk, solidsOf } from "./glb"
import { seedChance } from "./luck"
import { drawn } from "./stage"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false })) // which reads the page's address

beforeEach(() => {
  seedChance()
  loadFromDisk()
})
afterEach(() => void vi.restoreAllMocks())

const STEP = 0.1
const CHEESE = 0xf2c443

/** Goes on for some seconds, with something to look at after each step. */
function watch(visitors: Visitors, seconds: number, look: () => void) {
  for (let time = 0; time < seconds; time += STEP) {
    visitors.advance(STEP)
    look()
  }
}

/** The Pizza Parlor, who is busy there, and where what is drawn in one color is: of the room itself, or in somebody's flippers. */
async function pizzaParlor() {
  const { plan } = await loadRoom("pizzaParlor")
  const visitors = new Visitors(plan, ROOMS.pizzaParlor!)
  const doing = (what: string) => visitors.all.filter(({ outing }) => outing!.hangout.key.startsWith(what))
  const color = new THREE.Color()
  const inColor = ({ meshes }: Bits, hex: number) =>
    meshes.flatMap((mesh) =>
      drawn(mesh).filter((_, i) => {
        mesh.getColorAt(i, color)
        return color.getHex() === hex
      }),
    )
  const bits = new Bits(300)
  const parts = (hex: number) => {
    bits.clear()
    addRoomParts(bits, "pizzaParlor", visitors.clock, visitors)
    return inColor(bits, hex)
  }
  const pets = await loadModels(["pet", "petGrumpy", "petToothy", "pizzaSlice"])
  const crowd = new CrowdLayer(await loadPenguin(), pets, { penguins: 40, pets: 1, bits: 300 })
  const held = (hex: number) => {
    crowd.clear()
    crowd.draw(visitors, 0)
    return inColor(crowd.bits, hex)
  }
  /** Where the slices of all pizzas are that are carried or eaten. */
  const slices = () => {
    held(CHEESE)
    return drawn(crowd.prop("pizzaSlice").mesh)
  }
  return { plan, visitors, doing, parts, held, slices }
}

test("the cook bakes each pizza in the oven behind it and puts it on the counter, from where the waiter takes it, or else fetches one from the kitchen", async () => {
  const { plan, visitors, doing, held } = await pizzaParlor()
  const [[cook], [waiter]] = [doing("cook"), doing("wait")]
  const post = plan.spots.find(({ activity }) => activity === "cook")!
  const [baked, taken] = [new Set<number>(), new Set<object>()]
  let [round, last, ready, inKitchen, most] = [0, Infinity, 1, 0, 0]
  const wrong: string[] = []
  watch(visitors, 1200, () => {
    const { time } = cook!.rest!
    if (time < last && last !== Infinity) round++
    if (last < COOKING.served && time >= COOKING.served) ready++
    last = time
    const step = currentStep(waiter!)!
    if (step.stay?.takes && !taken.has(step)) {
      taken.add(step)
      ready--
    }
    if (waiter!.rest && Math.abs(waiter!.fromZ - plan.kitchen!.z) < 0.01) inKitchen++
    const pizzas = held(CHEESE).filter(({ y }) => y > 0)
    if (time > COOKING.waits && time < COOKING.fetches) {
      // Alone in there, more than half a tile behind the cook.
      if (pizzas.filter(({ x }) => x < post.x - 0.5).length !== 1) wrong.push(`none in the oven at ${time}`)
      baked.add(round)
    }
    if ((time < COOKING.sauces || time > COOKING.served) && pizzas.length !== ready)
      wrong.push(`${pizzas.length} for ${ready} on the counter`)
    most = Math.max(most, ready)
  })
  expect(wrong).toEqual([])
  expect(most).toBeLessThanOrEqual(READY.length)
  expect(baked.size).toBeGreaterThan(15)
  expect(taken.size).toBeGreaterThan(15)
  expect(inKitchen).toBeGreaterThan(20)
})

test("the cook tosses the dough, spreads sauce in rounds, and turns around with the peel", async () => {
  const { plan, visitors, doing, held } = await pizzaParlor()
  const [cook] = doing("cook")
  const { x, y } = plan.spots.find(({ activity }) => activity === "cook")!
  const [DOUGH, PEEL, STEEL] = [0xf3dfb2, 0xc79a5c, 0x9fb0c0]
  const isThere = (at: THREE.Vector3) => Math.abs(at.x - x) < 1.2 && at.y > y
  const highest: number[] = []
  const ladle: number[] = []
  const peel: number[] = []
  watch(visitors, 60, () => {
    const { time } = cook!.rest!
    if (time < COOKING.sauces)
      highest.push(
        Math.max(
          ...held(DOUGH)
            .filter(isThere)
            .map((at) => at.y),
        ),
      )
    else if (time > COOKING.sauces + 1 && time < COOKING.tops - 1) ladle.push(held(STEEL).find(isThere)!.z)
    if (time > COOKING.waits && time < COOKING.out)
      peel.push(
        Math.min(
          ...held(PEEL)
            .filter(isThere)
            .map((at) => at.x),
        ),
      )
  })
  expect(Math.min(...highest)).toBeLessThan(y + 0.4) // on the counter
  expect(Math.max(...highest)).toBeGreaterThan(y + 0.9) // over its hat
  expect(Math.max(...ladle) - Math.min(...ladle)).toBeGreaterThan(0.12)
  expect(Math.max(...peel)).toBeLessThan(x - 0.45) // before the oven or in it
})

test("the waiter takes each pizza over the edge of the counter and puts it on the table without a jump", async () => {
  const { visitors, doing, held, slices } = await pizzaParlor()
  const [waiter] = doing("wait")
  let ready = held(CHEESE)
  const isSolid = solidsOf("rooms/pizzaParlor")
  const [sunk, jumps]: [number[], number[]] = [[], []]
  let last: THREE.Vector3 | undefined
  let [served, early] = [0, 0] // before it is on the table
  watch(visitors, 600, () => {
    const { takes, puts } = currentStep(waiter!)?.stay ?? {}
    const { time } = waiter!.rest ?? { time: 0 }
    const from = takes ?? puts
    const lay = ready
    ready = held(CHEESE)
    if (!from || time > REACH.ends) return void (last = undefined)
    const old = last ?? new THREE.Vector3(waiter!.toX, 0.3, waiter!.toZ)
    const now = slices().toSorted((a, b) => a.distanceTo(old) - b.distanceTo(old))[0]!
    if (last) jumps.push(now.distanceTo(last))
    else if (takes) jumps.push(Math.min(...lay.map((at) => at.distanceTo(now)))) // from where one lay
    if (takes) for (const side of [-0.07, 0, 0.07]) if (isSolid([now.x + side, now.y + 0.012, now.z])) sunk.push(time)
    if (puts) {
      const guest = doing("eat").find(({ toX, toZ }) => Math.hypot(toX - puts.x, toZ - puts.z) < 0.6)!
      if ((guest.rest!.seconds !== Infinity) !== time >= REACH.there) early++
      if (time >= REACH.there) served++
    }
    last = now
  })
  expect(sunk).toEqual([])
  expect(Math.max(...jumps)).toBeLessThan(0.4)
  expect(served).toBeGreaterThan(20)
  expect(early).toBe(0)
})

test("the kitchen's doors swing away from the waiter, who never walks through them, and the front doors open for whoever comes or goes", async () => {
  const { visitors, doing, parts } = await pizzaParlor()
  const [waiter] = doing("wait")
  const [wall, kitchen, front] = [-2.24 * 1.55, -2 * 1.55, 0.15 * 1.55]
  const at = { x: 0, y: 0, z: 0 }
  /** How far the middle of what is drawn in one color near there is from the wall, toward the viewer. */
  const swung = (hex: number, middle: number) => {
    const all = parts(hex).filter(({ x }) => Math.abs(x - middle) < 0.75)
    return all.reduce((sum, { z }) => sum + z - wall, 0) / all.length
  }
  let [through, guests, closed, shut] = [0, 0, 0, 0]
  const wrong: string[] = []
  expect(Math.abs(swung(0xb2d6e4, front))).toBeLessThan(1e-5) // in the first picture, for nobody in sight
  watch(visitors, 900, () => {
    visitors.locate(waiter!, at)
    const doors = swung(0x7c6424, kitchen)
    if (Math.abs(at.z - wall) < 0.15 && Math.abs(at.x - kitchen) < 0.5) {
      through++
      if (!(doors * Math.sign(waiter!.toZ - waiter!.fromZ) > 0.15)) wrong.push(`into the kitchen's doors: ${doors}`)
    } else if (Math.hypot(at.z - wall, at.x - kitchen) > 1.5) {
      closed++
      if (!(Math.abs(doors) < 1e-5)) wrong.push(`open for nobody: ${doors}`)
    }
    let nearest = Infinity
    for (const walker of visitors.all) {
      visitors.locate(walker, at)
      if (!walker.rest) nearest = Math.min(nearest, Math.hypot(at.z - wall, at.x - front))
      if (walker.rest || Math.abs(at.z - wall) > 0.15 || Math.abs(at.x - front) > 0.5) continue
      guests++
      if (!(swung(0xb2d6e4, front) > 0.25)) wrong.push("into the front doors")
    }
    if (nearest < 1.7) return
    shut++
    if (!(Math.abs(swung(0xb2d6e4, front)) < 1e-5)) wrong.push("the front doors open for nobody")
  })
  expect(wrong).toEqual([])
  expect(Math.min(through, guests)).toBeGreaterThan(20)
  expect(Math.min(closed, shut)).toBeGreaterThan(1000)
})

test("pizzas come along the conveyor at one pace, and are only gone once they are in the oven", async () => {
  const { visitors, parts } = await pizzaParlor()
  let before = parts(CHEESE).map(({ z }) => z)
  const paces: number[] = []
  const ends: number[] = []
  watch(visitors, 30, () => {
    const now = parts(CHEESE).map(({ z }) => z)
    for (const z of before) {
      const next = Math.min(...now.filter((each) => each > z))
      if (next === Infinity) ends.push(z)
      else paces.push(next - z)
    }
    before = now
  })
  expect(paces.length).toBeGreaterThan(500)
  expect(Math.min(...paces)).toBeCloseTo(0.11 * 1.55 * STEP, 4)
  expect(Math.max(...paces)).toBeCloseTo(0.11 * 1.55 * STEP, 4)
  expect(ends.length).toBeGreaterThan(3)
  expect(Math.min(...ends)).toBeGreaterThan(-0.72 * 1.55) // the back of the oven
})

test("whoever sings or plays does so for whole songs and bows with the other, and those at the tables clap only for them", async () => {
  const { visitors } = await pizzaParlor()
  const wrong = new Set<string>()
  let most = 0
  watch(visitors, 1500, () => {
    const isOver = visitors.clock % (SONG + APPLAUSE) >= SONG
    const at = (what: string) => visitors.all.filter(({ rest, outing }) => rest && outing!.hangout.key.startsWith(what))
    const poses = (all: typeof visitors.all) => new Set(all.map(({ rest }) => rest!.pose))
    const musicians = [...at("play"), ...at("sing")]
    const listeners = [...at("watch"), ...at("eat").filter(({ rest }) => rest!.seconds === Infinity)]
    const bows = isOver && musicians.length > 0
    if ([...poses(musicians)].some((pose) => (pose === "bow") !== bows)) wrong.add("musicians")
    if ([...poses(listeners)].some((pose) => (pose === "clap") !== bows)) wrong.add("listeners")
    if (bows && listeners.length > 0) most = Math.max(most, musicians.length)
  })
  expect(wrong).toEqual(new Set())
  expect(most).toBe(2)
})
