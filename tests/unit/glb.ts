import { readFileSync } from "node:fs"
import * as THREE from "three"
import { MeshBVH } from "three-mesh-bvh"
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
  meshes: { primitives: { attributes: { POSITION: number; NORMAL: number }; indices: number; material: number }[] }[]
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

/** The pieces of rooms that open, and the light of lamps. */
const OPENS = /^piece_(hatch|door|lift|curtain|beams)/

/**
 * A model's triangles, each as its three corners, from every node or only the one named. Only for nodes that are drawn
 * where they were made, or pieces of a room, which are here as they are before the game moves them.
 */
export function trianglesOf(name: string, only?: string): Point[][] {
  const { gltf, data } = readGlb(name)
  const start = (accessor: Gltf["accessors"][number]) =>
    (gltf.bufferViews[accessor.bufferView!]!.byteOffset ?? 0) + (accessor.byteOffset ?? 0)
  const triangles: Point[][] = []
  for (const node of gltf.nodes) {
    if (node.mesh === undefined || (only !== undefined && node.name !== only)) continue
    if (OPENS.test(node.name) && only === undefined) continue
    const [x, y, z] = node.translation && node.name.startsWith("piece_") ? node.translation : [0, 0, 0]
    if (node.rotation || node.scale || (node.translation && !x && !y && !z))
      throw new Error(`${name}: ${node.name} is moved`)
    for (const { attributes, indices } of gltf.meshes[node.mesh]!.primitives) {
      const positions = gltf.accessors[attributes.POSITION]!
      const at = start(positions)
      const stride = gltf.bufferViews[positions.bufferView!]!.byteStride ?? 12
      const corner = (i: number): Point =>
        [x!, y!, z!].map((from, k) => from + data.readFloatLE(at + i * stride + 4 * k)) as Point
      const order = gltf.accessors[indices]!
      const read = INDEX_READERS[order.componentType]!
      const index = (i: number) => read(data, start(order) + i * read.size)
      for (let i = 0; i < order.count; i += 3) triangles.push([index(i), index(i + 1), index(i + 2)].map(corner))
    }
  }
  return triangles
}

/** Finds quickly which triangles a ray meets. */
function treeOf(triangles: Point[][]): MeshBVH {
  const corners = new Float32Array(triangles.flat(2))
  return new MeshBVH(new THREE.BufferGeometry().setAttribute("position", new THREE.BufferAttribute(corners, 3)))
}

const DOWN = new THREE.Vector3(0, -1, 0)

/** Tells how far these triangles are from a point in some direction; Infinity where there are none. */
export function farTo(triangles: Point[][]): (from: THREE.Vector3, to: THREE.Vector3) => number {
  const tree = treeOf(triangles)
  // Not right along an edge, where it could slip through.
  const nudge = new THREE.Vector3(0.0013, 0.0017, 0.0011)
  return (from, to) =>
    tree.raycastFirst(new THREE.Ray(from.clone().add(nudge), to), THREE.DoubleSide)?.distance ?? Infinity
}

/** Tells how high the surface of these triangles is under a point, or at most `above` over it; -Infinity where there is none. */
export function surfaceOf(triangles: Point[][]): (point: Point, above: number) => number {
  const tree = treeOf(triangles)
  return ([x, up, z], above) =>
    tree.raycastFirst(new THREE.Ray(new THREE.Vector3(x, up + above, z), DOWN), THREE.DoubleSide)?.point.y ?? -Infinity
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
const LEVEL = [
  [1, 0.0013, 0.31],
  [-0.42, 0.0011, 1],
  [-1, -0.0012, -0.23],
  [0.37, 0.0007, -1],
  [0.8, -0.0009, 0.77],
].map(([x, y, z]) => new THREE.Vector3(x, y, z).normalize())

/** How close together two surfaces count as one, such as those of a cupboard and the wall that it stands at. */
const SAME = 1e-4

/**
 * Tells whether a point is inside something solid in a model: a ray from there meets first a surface that it comes out of,
 * even if it goes right into another thing there, or comes out of more surfaces nearby than it goes into. For that count,
 * what is farther off is left out, such as the paint on a wall, which has no back. Rays in several directions vote, in case
 * one grazes an edge.
 */
export function solidsOf(name: string): (point: Point) => boolean {
  const tree = treeOf(trianglesOf(name))
  return (point) => {
    const isOut = (direction: THREE.Vector3) => {
      const met = tree
        .raycast(new THREE.Ray(new THREE.Vector3(...point), direction), THREE.DoubleSide)
        // 1 where it comes out of something, -1 where it goes in.
        .map(({ distance, face }) => ({ distance, way: Math.sign(face!.normal.dot(direction)) }))
      const first = Math.min(...met.map(({ distance }) => distance))
      const nearby = met.filter(({ distance }) => distance < NEARBY)
      return (
        !met.some(({ distance, way }) => way > 0 && distance < first + SAME) &&
        nearby.reduce((sum, { way }) => sum + way, 0) <= 0
      )
    }
    let out = 0 // two votes for that are enough to stop
    return LEVEL.every((ray) => !isOut(ray) || ++out < 2)
  }
}
