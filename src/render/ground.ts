import * as THREE from "three"
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js"
import type { Spot } from "../sim/shapes"
import type { Ground } from "../sim/layout"
import { BANK, GROUNDS } from "../sim/town"

/**
 * The color of each kind of flat ground, of its edge if it has one, and how high it lies. Kinds that overlap lie far
 * enough apart not to flicker into each other from the farthest view, and all low enough for penguins to walk over.
 */
const LOOKS: Record<Exclude<Ground["look"], "bank">, { color: number; edge?: number; height: number }> = {
  trodden: { color: 0xe3e6f3, height: 0.003 },
  dirt: { color: 0xb3a797, height: 0.006 },
  deck: { color: 0x8a6852, edge: 0x6b4d3c, height: 0.006 },
  pavement: { color: 0xd3c6b2, edge: 0xa8937f, height: 0.011 },
  road: { color: 0x66627f, edge: 0x524f68, height: 0.011 },
  brick: { color: 0xcfa794, edge: 0xa5695a, height: 0.016 },
}
const [BANK_TOP, BANK_SIDE] = [0xffffff, 0xc9d3e8]
/** How much higher a piece of ground lies than its edge, which shows round it. */
const LIFT = 0.003
const EDGE = 0.14

/** An outline drawn in on every side. */
function inset(outline: readonly Spot[], by: number): Spot[] {
  const middle = signedArea(outline) > 0 ? 1 : -1
  return outline.map(([x, z], i) => {
    const [x1, z1] = outline[(i + outline.length - 1) % outline.length]!
    const [x2, z2] = outline[(i + 1) % outline.length]!
    const share = (middle * by) / (Math.hypot(x2 - x1, z2 - z1) || 1)
    return [x - (z2 - z1) * share, z + (x2 - x1) * share]
  })
}

const signedArea = (outline: readonly Spot[]) =>
  outline.reduce((sum, [x, z], i) => {
    const [x2, z2] = outline[(i + 1) % outline.length]!
    return sum + x * z2 - x2 * z
  }, 0)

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

/** The sloping side of a bank, from one outline up to another. */
function slope(low: readonly Spot[], high: readonly Spot[], height: number, color: number) {
  const corners = low.flatMap(([x, z], i) => [x, 0, z, high[i]![0], height, high[i]![1]])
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
      return [slope(outline, top, BANK.height, BANK_SIDE), flat(top, BANK.height, BANK_TOP)]
    }
    const { color, edge, height } = LOOKS[look]
    if (edge === undefined) return [flat(outline, height, color)]
    return [flat(outline, height, edge), flat(inset(outline, EDGE), height + LIFT, color)]
  })
  const mesh = new THREE.Mesh(mergeGeometries(pieces), new THREE.MeshLambertMaterial({ vertexColors: true }))
  mesh.receiveShadow = true
  return mesh
}
