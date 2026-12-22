import { readFileSync } from "node:fs"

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
  bufferViews: { byteOffset?: number; byteStride?: number }[]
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
  return { gltf, data: file.subarray(20 + length + 8) }
}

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
