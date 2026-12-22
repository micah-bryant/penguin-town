import * as THREE from "three"
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js"
import { inset, isInside, signedArea, type Spot } from "../sim/shapes"
import type { Ground } from "../sim/layout"
import { BANK, GROUNDS, STEP, stepsOf } from "../sim/town"

/**
 * The color of each kind of flat ground, of its edge if it has one, and how high it lies. Kinds that overlap lie far
 * enough apart not to flicker into each other from the farthest view, and all low enough for penguins to walk over.
 */
const LOOKS: Record<Exclude<Ground["look"], "bank" | "terrace">, { color: number; edge?: number; height: number }> = {
  trodden: { color: 0xe3e6f3, height: 0.003 },
  dirt: { color: 0xb3a797, height: 0.006 },
  deck: { color: 0x8a6852, edge: 0x6b4d3c, height: 0.006 },
  pavement: { color: 0xc9c1b8, edge: 0xa38b80, height: 0.011 },
  road: { color: 0x66627f, edge: 0x524f68, height: 0.011 },
  brick: { color: 0xcfa794, edge: 0xa5695a, height: 0.016 },
}
const [BANK_TOP, BANK_SIDE] = [0xf4f8ff, 0xc9d3e8]
/** The brick steps up to a terrace, and its paving. */
const [STEP_TOP, STEP_SIDE, PAVING] = [0xb99a88, 0x957363, 0xd3c6b2]
/** How much higher a piece of ground lies than its edge, which shows round it. */
const LIFT = 0.003
const EDGE = 0.14

function painted(geometry: THREE.BufferGeometry, color: number): THREE.BufferGeometry {
  const { count } = geometry.getAttribute("position")
  const { r, g, b } = new THREE.Color(color)
  const colors = new Float32Array(count * 3)
  for (let i = 0; i < count; i++) colors.set([r, g, b], i * 3)
  return geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3))
}

function flat(outline: readonly Spot[], height: number, color: number) {
  const shape = new THREE.Shape(outline.map(([x, z]) => new THREE.Vector2(x, -z)))
  return painted(new THREE.ShapeGeometry(shape).rotateX(-Math.PI / 2).translate(0, height, 0), color)
}

/** How wide the planks of a deck are, how long, and how wide the dark lines between them. */
const PLANK = { width: 0.36, length: 2.7, line: 0.028 }

/** The lines between a deck's planks, which run from front to back, each ending beside the middle of the next. */
function plankLines(outline: readonly Spot[], height: number, color: number) {
  const line = (x: number, z: number, width: number, depth: number) =>
    painted(new THREE.PlaneGeometry(width, depth).rotateX(-Math.PI / 2).translate(x, height, z), color)
  const [xs, zs] = [outline.map(([x]) => x), outline.map(([, z]) => z)]
  const lines: THREE.BufferGeometry[] = []
  for (let x = Math.min(...xs) + PLANK.width, row = 0; x < Math.max(...xs); x += PLANK.width, row++) {
    const ends = outline.flatMap(([x1, z1], i) => {
      const [x2, z2] = outline[(i + 1) % outline.length]!
      return x1 > x !== x2 > x ? [z1 + ((z2 - z1) * (x - x1)) / (x2 - x1)] : []
    })
    const [back, front] = [Math.min(...ends), Math.max(...ends)]
    lines.push(line(x, (back + front) / 2, PLANK.line, front - back))
    for (let z = Math.min(...zs) + (row % 2) * (PLANK.length / 2); z < front; z += PLANK.length)
      if ([x, x + PLANK.width].every((edge) => isInside(outline, [edge, z])))
        lines.push(line(x + PLANK.width / 2, z, PLANK.width, PLANK.line))
  }
  return mergeGeometries(lines)
}

/** The side of a bank or a step, from one outline up to another. */
function side(low: readonly Spot[], from: number, high: readonly Spot[], to: number, color: number) {
  const corners = low.flatMap(([x, z], i) => [x, from, z, high[i]![0], to, high[i]![1]])
  const next = (i: number) => ((i + 1) % low.length) * 2
  const upward = signedArea(low) > 0
  const faces = low.flatMap((_, i) => {
    const [a, b, c, d] = [i * 2, i * 2 + 1, next(i), next(i) + 1]
    return upward ? [a, b, c, c, b, d] : [a, c, b, c, d, b]
  })
  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(corners, 3))
  geometry.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(low.length * 4), 2))
  geometry.setIndex(faces)
  geometry.computeVertexNormals()
  return painted(geometry, color)
}

/** All the ways, pavements and banks, in one piece. */
export function createGround(): THREE.Mesh {
  const pieces = GROUNDS.flatMap(({ look, outline }) => {
    if (look === "bank") {
      const top = inset(outline, BANK.slope)
      return [side(outline, 0, top, BANK.height, BANK_SIDE), flat(top, BANK.height, BANK_TOP)]
    }
    if (look === "terrace") {
      const steps = stepsOf(outline)
      const paving = flat(inset(steps.at(-1)!, 0.07), steps.length * STEP.height + LIFT, PAVING)
      return steps
        .flatMap((step, k) => {
          const [low, high] = [k * STEP.height, (k + 1) * STEP.height]
          return [side(step, low, step, high, STEP_SIDE), flat(step, high, STEP_TOP)]
        })
        .concat(paving)
    }
    const { color, edge, height } = LOOKS[look]
    if (edge === undefined) return [flat(outline, height, color)]
    const inner = inset(outline, EDGE)
    const paved = [flat(outline, height, edge), flat(inner, height + LIFT, color)]
    if (look === "deck") paved.push(plankLines(inner, height + 2 * LIFT, edge))
    return paved
  })
  const mesh = new THREE.Mesh(mergeGeometries(pieces), new THREE.MeshLambertMaterial({ vertexColors: true }))
  mesh.receiveShadow = true
  return mesh
}
