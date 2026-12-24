import { readFileSync } from "node:fs"
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js"
import { vi } from "vitest"

await MeshoptDecoder.ready

/** What scripts/pack.ts does to the rooms. */
const PACKED = "KHR_meshopt_compression"
/** Where numbers are packed, and how. */
interface Packed {
  byteOffset: number
  byteLength: number
  byteStride: number
  count: number
  mode: string
  filter?: string
}

/** The parts of a .glb file's description that the tests read. */
export interface Gltf {
  accessors: {
    count: number
    componentType: number
    type: string
    min?: number[]
    max?: number[]
    bufferView?: number
    byteOffset?: number
  }[]
  bufferViews: { byteOffset?: number; byteStride?: number; extensions?: { [PACKED]: Packed } }[]
  materials: { name: string }[]
  nodes: { name: string; mesh?: number; translation?: number[]; rotation?: number[]; scale?: number[] }[]
  meshes: { primitives: { attributes: { POSITION: number }; indices: number; material: number }[] }[]
}

/** A model's description and its binary data, from src/models/<name>.glb. */
export function readGlb(name: string): { gltf: Gltf; data: Buffer } {
  const file = readFileSync(`src/models/${name}.glb`)
  const length = file.readUInt32LE(12)
  const gltf = JSON.parse(file.toString("utf8", 20, 20 + length)) as Gltf
  // The binary chunk follows the description, after its own length and type.
  const data = file.subarray(20 + length + 8)
  return { gltf, data: gltf.bufferViews[0]!.extensions ? unpacked(gltf, data) : data }
}

/** The numbers of a packed model, each where its description says that it would be in one that isn't packed. */
function unpacked({ bufferViews }: Gltf, data: Buffer): Buffer {
  const parts = bufferViews.map(({ extensions }) => {
    const { byteOffset, byteLength, byteStride, count, mode, filter } = extensions![PACKED]
    const numbers = Buffer.alloc(count * byteStride)
    const from = data.subarray(byteOffset, byteOffset + byteLength)
    MeshoptDecoder.decodeGltfBuffer(numbers, count, byteStride, from, mode, filter)
    return numbers
  })
  return Buffer.concat(parts)
}

/** Has the game read its models from the disk, as there is no server. */
export const loadFromDisk = () =>
  vi.spyOn(globalThis, "fetch").mockImplementation(async (address) => {
    const path = String(address).slice(String(address).indexOf("src/models/"))
    return new Response(new Uint8Array(readFileSync(path)))
  })

export type Point = [x: number, up: number, z: number]

/** How to read one index of each size that glTF allows: 8, 16 or 32 bits. */
const INDEX_READERS: Record<number, ((data: Buffer, at: number) => number) & { size: number }> = {
  5121: Object.assign((data: Buffer, at: number) => data.readUInt8(at), { size: 1 }),
  5123: Object.assign((data: Buffer, at: number) => data.readUInt16LE(at), { size: 2 }),
  5125: Object.assign((data: Buffer, at: number) => data.readUInt32LE(at), { size: 4 }),
}

/**
 * A model's triangles, each as its three corners, from every node or only the one named. Only for nodes that are drawn
 * where they were made, with nothing moving them.
 */
export function trianglesOf(name: string, only?: string): Point[][] {
  const { gltf, data } = readGlb(name)
  const start = (accessor: Gltf["accessors"][number]) =>
    (gltf.bufferViews[accessor.bufferView!]!.byteOffset ?? 0) + (accessor.byteOffset ?? 0)
  const triangles: Point[][] = []
  for (const node of gltf.nodes) {
    if (node.mesh === undefined || (only !== undefined && node.name !== only)) continue
    if (node.translation || node.rotation || node.scale) throw new Error(`${name}: ${node.name} is moved`)
    for (const { attributes, indices } of gltf.meshes[node.mesh]!.primitives) {
      const positions = gltf.accessors[attributes.POSITION]!
      const at = start(positions)
      const stride = gltf.bufferViews[positions.bufferView!]!.byteStride ?? 12
      const corner = (i: number): Point =>
        [0, 4, 8].map((offset) => data.readFloatLE(at + i * stride + offset)) as Point
      const order = gltf.accessors[indices]!
      const read = INDEX_READERS[order.componentType]!
      const index = (i: number) => read(data, start(order) + i * read.size)
      for (let i = 0; i < order.count; i += 3) triangles.push([index(i), index(i + 1), index(i + 2)].map(corner))
    }
  }
  return triangles
}

/** How high a model's surface is under a point, or at most `above` over it; -Infinity where there is none. */
export function surfaceUnder(triangles: Point[][], [x, up, z]: Point, above: number): number {
  let highest = -Infinity
  for (const [a, b, c] of triangles as [Point, Point, Point][]) {
    const area = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
    if (Math.abs(area) < 1e-9) continue // seen from above it is only a line
    const u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / area
    const v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / area
    if (u < 0 || v < 0 || u + v > 1) continue
    const height = a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1])
    if (height <= up + above) highest = Math.max(highest, height)
  }
  return highest
}

/**
 * Points over all of a model's surface that matter for bumping into it: its corners and points along every edge, no
 * further apart than `step`. Only for unmoved models (see trianglesOf).
 */
export function edgePointsOf(name: string, step: number): Point[] {
  const points: Point[] = []
  for (const triangle of trianglesOf(name))
    for (const [k, a] of triangle.entries()) {
      const b = triangle[(k + 1) % 3]!
      const parts = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / step)
      for (let j = 0; j < parts; j++)
        points.push(a.map((value, axis) => value + ((b[axis]! - value) * j) / parts) as Point)
    }
  return points
}

/** How far off a surface can be that tells something about a point, about as far as furniture is large. */
const NEARBY = 1
/** Some directions for rays, all nearly level, as the web models leave out faces that point straight down. */
const LEVEL: Point[] = [
  [1, 0.0013, 0.31],
  [-0.42, 0.0011, 1],
  [-1, -0.0012, -0.23],
  [0.37, 0.0007, -1],
  [0.8, -0.0009, 0.77],
]

/**
 * Tells whether a point is inside something solid in a model: a ray from there meets first a surface that it comes out of,
 * or comes out of more surfaces nearby than it goes into. What is farther off doesn't count, such as the paint on a wall,
 * which has no back. Rays in several directions vote, in case one grazes an edge.
 */
export function solidsOf(name: string): (point: Point) => boolean {
  const triangles = (trianglesOf(name) as [Point, Point, Point][]).map((corners) => {
    const heights = corners.map(([, up]) => up)
    return { corners, low: Math.min(...heights) - 0.05, high: Math.max(...heights) + 0.05 }
  })
  /** The triangles that a ray from so high up may meet, by that height in steps of 1/50. */
  const levels: (typeof triangles)[] = []
  return (point) => {
    const level = Math.round(point[1] * 50)
    const near = (levels[level] ??= triangles.filter(({ low, high }) => low < level / 50 && high > level / 50))
    const isOut = (ray: Point) => {
      const met = near.map(({ corners }) => crossing(point, ray, corners)).filter((far) => far !== 0)
      const first = met.reduce((best, far) => (Math.abs(far) < Math.abs(best) ? far : best), -Infinity)
      const nearby = met.filter((far) => Math.abs(far) < NEARBY)
      return first < 0 && nearby.reduce((sum, far) => sum + Math.sign(far), 0) <= 0
    }
    let out = 0 // two votes for that are enough to stop
    return LEVEL.every((ray) => !isOut(ray) || ++out < 2)
  }
}

const minus = (p: Point, q: Point): Point => [p[0] - q[0], p[1] - q[1], p[2] - q[2]]
const cross = (p: Point, q: Point): Point => [
  p[1] * q[2] - p[2] * q[1],
  p[2] * q[0] - p[0] * q[2],
  p[0] * q[1] - p[1] * q[0],
]
const dot = (p: Point, q: Point) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2]

/** How far off a ray comes out of a triangle's surface, less than 0 if it goes in there, and 0 if it misses (Möller and Trumbore's test). */
function crossing(from: Point, ray: Point, [a, b, c]: [Point, Point, Point]): number {
  const [side1, side2] = [minus(b, a), minus(c, a)]
  const p = cross(ray, side2)
  const det = dot(side1, p)
  if (Math.abs(det) < 1e-12) return 0
  const s = minus(from, a)
  const q = cross(s, side1)
  const [u, v] = [dot(s, p) / det, dot(ray, q) / det]
  const far = dot(side2, q) / det
  return u >= 0 && v >= 0 && u + v <= 1 && far > 0 ? -Math.sign(det) * far : 0
}
