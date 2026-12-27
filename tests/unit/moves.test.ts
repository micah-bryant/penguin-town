import * as THREE from "three"
import { expect, test, vi } from "vitest"
import { loadPenguin } from "../../src/render/assets"
import { addBrush, addCups, addHeld, Bits } from "../../src/render/held"
import { Movers } from "../../src/render/moves"
import { PenguinLayer } from "../../src/render/penguins"
import { POSES, STANDING, type Stance } from "../../src/render/poses"
import type { Pose } from "../../src/sim/pose"
import { loadFromDisk } from "./glb"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: false })) // which reads the page's address

const HERE = { x: 0, y: 0, z: 0, heading: 0 }
const FAR = true

const stanceOf = (pose: Pose, time: number): Stance => {
  const stance = { ...STANDING }
  POSES[pose](time, stance)
  return stance
}
/** How far apart two stances are, where that is most. */
const between = (one: Stance, other: Stance) =>
  Math.max(...(Object.keys(one) as (keyof Stance)[]).map((name) => Math.abs(one[name] - other[name])))

test.each([1 / 60, 0.1, 0.25])("limbs get to a new pose and stay there, in steps of %f seconds", (step) => {
  const movers = new Movers()
  const goal = stanceOf("hold", 0)
  for (let i = 0; i < 4; i++) movers.move(0, HERE, "stand", 0, step, FAR)
  let farthest = 0
  for (let time = 0; time < 2; time += step) {
    movers.move(0, HERE, "hold", time, step, FAR)
    farthest = Math.max(farthest, movers.now.leftForward)
  }
  expect(between(movers.now, goal)).toBeLessThan(0.002)
  expect(farthest).toBeLessThan(goal.leftForward * 1.25)
})

test("they go a little past it at first, and never jump", () => {
  const movers = new Movers()
  movers.move(0, HERE, "stand", 0, 1 / 60, FAR)
  const ups = Array.from({ length: 60 }, (_, i) => {
    movers.move(0, HERE, "hold", i / 60, 1 / 60, FAR)
    return movers.now.leftForward
  })
  expect(Math.max(...ups)).toBeGreaterThan(stanceOf("hold", 0).leftForward * 1.03)
  expect(Math.max(...ups.map((up, i) => Math.abs(up - (ups[i - 1] ?? 0))))).toBeLessThan(0.3)
})

test.each([1 / 120, 1 / 60, 0.1])(
  "poses that change to and fro all the time don't shake anybody, in steps of %f seconds",
  (step) => {
    const movers = new Movers()
    let farthest = 0
    for (let k = 0; k < 600; k++) {
      movers.move(0, HERE, k % 2 ? "lead" : "guide", 0, step, false)
      farthest = Math.max(farthest, ...Object.values(movers.now).map(Math.abs))
    }
    expect(farthest).toBeLessThan(2.3)
  },
)

test.each(["applaud", "hold", "eat", "dance"] as Pose[])(
  "flippers crossed in front swing back and don't jump: %s",
  (pose) => {
    const movers = new Movers()
    let last: number | undefined
    let most = 0
    for (let time = 0; time < 24; time += 1 / 60) {
      movers.move(0, HERE, time % 4 < 3 ? pose : "stand", time, 1 / 60, FAR)
      most = Math.max(most, Math.abs(movers.now.leftOut - (last ?? movers.now.leftOut)))
      last = movers.now.leftOut
    }
    expect(most).toBeLessThan(0.45)
  },
)

// What is in the flippers goes by the same clock as the pose, and so does whoever takes part.
test.each([
  "drink",
  "eat",
  "munch",
  "read",
  "brew",
  "blend",
  "hoops",
  "volley",
  "cook",
  "getCan",
  "press",
  "throw",
  "swing",
  "applaud",
  "snack",
  "pet",
  "groom",
  "write",
  "phone",
] as Pose[])("whoever does this has its flippers where they should be all the time: %s", (pose) => {
  const movers = new Movers()
  const late: number[] = []
  for (let time = 0; time < 24; time += 1 / 60) {
    movers.move(3, HERE, pose, time, 1 / 60, false)
    const goal = stanceOf(pose, time)
    for (const name of ["leftForward", "rightForward", "leftOut", "rightOut"] as const)
      late.push(Math.abs(movers.now[name] - goal[name]))
  }
  // All but when it takes hold of something else all of a sudden.
  expect(late.filter((gap) => gap > 0.12).length / late.length).toBeLessThan(0.03)
})

test("in the first picture a penguin at rest stands as it always has, and later breathes and looks around in its own way", () => {
  const movers = new Movers()
  const after = (i: number, seconds: number) => {
    const all: Stance[] = []
    for (let time = 0; time <= seconds; time += 0.1) {
      movers.move(i, HERE, "stand", time, time === 0 ? 0 : 0.1, false)
      all.push({ ...movers.now })
    }
    return all
  }
  const [one, other] = [after(0, 60), after(1, 60)]
  expect(between(one[0]!, STANDING)).toBe(0)
  for (const all of [one, other]) {
    expect(Math.max(...all.map(({ look }) => Math.abs(look)))).toBeGreaterThan(0.3)
    expect(all.filter(({ lids }) => lids > 0.5).length).toBeGreaterThan(5)
    expect(Math.max(...all.map(({ lean, bow }) => Math.abs(lean) + Math.abs(bow)))).toBeLessThan(0.08) // calm
  }
  expect(one.filter((stance, k) => between(stance, other[k]!) > 0.01).length).toBeGreaterThan(400)
  movers.forget()
  expect(after(0, 60)).toEqual(one) // no luck in it
})

test("whoever has to wait on its way stands still, with both feet down", () => {
  const movers = new Movers()
  const steps: number[] = []
  for (let k = 0; k < 120; k++) {
    const x = Math.min(k, 60) * 0.028 // 1.7 tiles a second, and then no farther
    movers.move(0, { ...HERE, x }, "walk", x, 1 / 60, false)
    steps.push(Math.abs(movers.now.leftStep) + movers.now.leftToes)
  }
  expect(Math.max(...steps.slice(0, 60))).toBeGreaterThan(0.3)
  expect(Math.max(...steps.slice(100))).toBeLessThan(0.01)
})

/** Where the tip of the left flipper is in a pose, and how far from there the nearest thing drawn is. */
async function gapTo(pose: Pose, time: number, draw: (bits: Bits) => void) {
  loadFromDisk()
  const { geometry, joint } = (await loadPenguin()).find(({ name }) => name === "leftFlipper")!
  const corners = geometry.getAttribute("position")
  const all = Array.from({ length: corners.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(corners, i))
  const tip = all.reduce((low, corner) => (corner.y < low.y ? corner : low))
  const { turn, leftForward, leftOut, bow, lift } = stanceOf(pose, time)
  tip.applyEuler(new THREE.Euler(-leftForward, 0, leftOut, "YXZ")).add(joint)
  tip.applyEuler(new THREE.Euler(bow, turn, 0, "YXZ")).y += lift
  const bits = new Bits(40)
  draw(bits)
  const matrix = new THREE.Matrix4()
  const gaps = bits.meshes.flatMap((mesh) =>
    Array.from({ length: mesh.count }, (_, i) => {
      mesh.getMatrixAt(i, matrix)
      return new THREE.Vector3().setFromMatrixPosition(matrix).distanceTo(tip)
    }),
  )
  return Math.min(...gaps)
}

test("a cup, a burger, a spatula and a brush are in the flipper, not beside it", async () => {
  for (const time of [0.3, 2, 3.7])
    expect(await gapTo("fry", time, (bits) => addHeld(bits, "fry", time, HERE))).toBeLessThan(0.08)
  for (const time of [1.2, 1.6])
    expect(await gapTo("brew", time, (bits) => addCups(bits, HERE, time, 1))).toBeLessThan(0.1)
  for (const time of [0.6, 2])
    expect(await gapTo("munch", time, (bits) => addHeld(bits, "munch", time, HERE))).toBeLessThan(0.12)
  for (const time of [0.1, 0.8])
    for (const pose of ["pet", "groom"] as const)
      expect(await gapTo(pose, time, (bits) => addBrush(bits, HERE, time, pose === "groom"))).toBeLessThan(0.1)
})

/** Penguins as they are drawn, and what the graphics chip gets to know about the head of the first one. */
async function drawnPenguins() {
  loadFromDisk()
  const penguins = new PenguinLayer(await loadPenguin(), 2, () => 1)
  const meshes = penguins.group.children as THREE.InstancedMesh<THREE.BufferGeometry, THREE.Material>[]
  const body = meshes.find(({ geometry }) => geometry.hasAttribute("head"))
  return {
    penguins,
    meshes,
    head: () => new THREE.Vector4().fromArray(body!.geometry.getAttribute("head").array),
  }
}

test("who has company looks there, with its hat, and shuts its eyes to sleep", async () => {
  const { penguins, head } = await drawnPenguins()
  const place = (pose: Pose, toward?: number) => {
    penguins.clear()
    penguins.forget()
    penguins.place(0, { ...HERE, toward }, pose, 0, 0)
    const hat = { ...HERE, tilt: new THREE.Quaternion() }
    penguins.bodyAt(hat, true)
    return new THREE.Vector3(0, 0, 1).applyQuaternion(hat.tilt).x
  }
  expect(place("stand", 0.6)).toBeGreaterThan(0.3) // to its left
  expect(head().y).toBeGreaterThan(0.15)
  expect(place("stand", -0.6)).toBeLessThan(-0.3)
  expect(head().w).toBe(0)
  place("doze")
  expect(head().w).toBe(1)
})

test("the shader turns heads and shuts lids, whatever Three.js calls its parts", async () => {
  const { meshes } = await drawnPenguins()
  const bodies = meshes.filter(({ geometry }) => geometry.hasAttribute("head"))
  expect(bodies.length).toBe(2) // feathers, and the rest
  for (const { geometry, material } of bodies) {
    const shader = { ...THREE.ShaderLib.lambert }
    material.onBeforeCompile(shader as unknown as THREE.WebGLProgramParametersWithUniforms, null as never)
    expect(shader.vertexShader).toMatch(/attribute vec4 head[^]*objectNormal = turned[^]*transformed = turned/)
    expect(geometry.getAttribute("lid").array.some((lid) => lid !== 0)).toBe(true)
  }
})

test("whoever turns takes the shorter way", () => {
  const movers = new Movers()
  movers.move(0, { ...HERE, heading: 3 }, "stand", 0, 1 / 60, FAR)
  for (let k = 0; k < 60; k++) {
    movers.move(0, { ...HERE, heading: -3 }, "stand", k / 60, 1 / 60, FAR)
    expect(Math.cos(movers.now.turn)).toBeLessThan(-0.9)
  }
})

test("whoever starts to run takes longer steps, and its feet never jump", () => {
  const movers = new Movers()
  const step = 1 / 60
  const longest = { walk: 0, run: 0 }
  let [z, last, most] = [0, 0, 0]
  for (let time = 0; time < 6; time += step) {
    const [pace, speed] = time < 3 ? (["walk", 1] as const) : (["run", 2] as const)
    z += speed * step
    movers.move(0, { ...HERE, z }, "walk", z, step, FAR)
    const { leftStep } = movers.now
    if (time > 0) most = Math.max(most, Math.abs(leftStep - last) / speed / step)
    longest[pace] = Math.max(longest[pace], leftStep)
    last = leftStep
  }
  expect(most).toBeLessThan(2.5) // times as fast as it goes
  expect(longest.run).toBeGreaterThan(longest.walk * 1.15)
})

/** How many things are drawn with whoever fries. */
const piecesAt = (time: number) => {
  const bits = new Bits(9)
  addHeld(bits, "fry", time, HERE)
  return bits.meshes.reduce((sum, { count }) => sum + count, 0)
}

test("a pancake is only poured once the cook has turned to the pan", () => {
  expect([0, 0.3].map(piecesAt)).toEqual([1, 1]) // the spatula
  expect([1.5, 6].map(piecesAt)).toEqual([3, 3])
})
