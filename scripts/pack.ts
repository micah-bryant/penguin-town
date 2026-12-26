// Packs the models of rooms, so that they download in less than half the time and look the same.
//   scripts/box.sh npm run pack:rooms
// blender/build_all.py runs this after it has built models. Rooms that are packed already stay as they are.
// The format is glTF's KHR_meshopt_compression, which three.js reads. Places and colors stay exactly as they are; the directions
// of surfaces take 4 bytes instead of 12, and are at most a degree off.
import { globSync, readFileSync, writeFileSync } from "node:fs"
import { MeshoptEncoder } from "meshoptimizer/encoder"

const PACKED = "KHR_meshopt_compression"
/** How often a whole number is halved to give those in a model: blender/compact.py rounds them to 1/4096 and so on. */
const HALVINGS: Record<string, number> = { POSITION: 12, COLOR_0: 8 }
/** Things shine through these, so their triangles stay in order. */
const SEE_THROUGH = new Set(["glass", "lampglass"])
const [BYTE, SHORT, LONG] = [5120, 5123, 5125] // glTF's names for whole numbers of 8 (with a sign), 16 and 32 bits
/** How a kind of numbers is packed, and how many bytes belong to one triangle's corner. */
const WAYS = {
  indices: { mode: "TRIANGLES", byteStride: 4 },
  vectors: { mode: "ATTRIBUTES", filter: "EXPONENTIAL", byteStride: 12 },
  normals: { mode: "ATTRIBUTES", filter: "OCTAHEDRAL", byteStride: 4 },
}

interface Accessor {
  bufferView: number
  componentType: number
  count: number
}
interface Gltf {
  accessors: Accessor[]
  bufferViews: { byteOffset?: number; byteLength: number }[]
  materials: { name: string }[]
  meshes: { primitives: { attributes: Record<string, number>; indices: number; material: number }[] }[]
}

/** Zeros that fill something up to a multiple of four bytes, as the parts of a .glb file have to be. */
const filler = ({ length }: Uint8Array) => Buffer.alloc(-length & 3)

/** A part of a .glb file: its length, its type and what is in it. */
function chunk(type: string, bytes: Buffer): Buffer {
  const head = Buffer.alloc(8)
  head.writeUInt32LE(bytes.length)
  head.write(type, 4, "latin1")
  return Buffer.concat([head, bytes])
}

/** The direction that three.js gets from two whole numbers, each from -127 to 127: a place on an unfolded octahedron. */
function unfolded(u: number, v: number): [number, number, number] {
  const z = 127 - Math.abs(u) - Math.abs(v)
  const fold = (a: number) => (z < 0 ? a + (a < 0 ? -z : z) : a)
  return [fold(u), fold(v), z]
}

/** Four bytes for a direction: those two numbers, 127, and one that isn't used. MeshoptEncoder.encodeFilterOct is up to 1.2 degrees off,
 * as it doesn't try which of the four pairs around a place fits best. */
function folded([x, y, z]: Float32Array): number[] {
  const size = 127 / (Math.abs(x!) + Math.abs(y!) + Math.abs(z!) || 1)
  let [u, v] = [x! * size, y! * size]
  if (z! < 0) [u, v] = [(127 - Math.abs(v)) * (u < 0 ? -1 : 1), (127 - Math.abs(u)) * (v < 0 ? -1 : 1)]
  const nearness = ([a, b]: number[]) => {
    const way = unfolded(a!, b!)
    return (way[0] * x! + way[1] * y! + way[2] * z!) / Math.hypot(...way)
  }
  const pairs = [Math.floor(u), Math.ceil(u)].flatMap((a) => [Math.floor(v), Math.ceil(v)].map((b) => [a, b]))
  return [...pairs.reduce((best, pair) => (nearness(pair) > nearness(best) ? pair : best)), 127, 0]
}

function pack(file: Buffer): Buffer {
  const start = 28 + file.readUInt32LE(12)
  const gltf = JSON.parse(file.toString("utf8", 20, start - 8)) as Gltf
  const bytesOf = ({ bufferView }: Accessor) => {
    const { byteOffset = 0, byteLength } = gltf.bufferViews[bufferView]!
    return new Uint8Array(file.subarray(start + byteOffset, start + byteOffset + byteLength)).buffer
  }

  const bufferViews: object[] = []
  const packed: Uint8Array[] = []
  let [end, unpackedEnd] = [0, 0]
  /** Gives an accessor these numbers, packed. */
  function put(accessor: Accessor, numbers: Uint8Array, what: keyof typeof WAYS) {
    const how = WAYS[what]
    const count = numbers.length / how.byteStride
    const bytes = MeshoptEncoder.encodeGltfBuffer(numbers, count, how.byteStride, how.mode, 1)
    const extension = { buffer: 0, byteOffset: end, byteLength: bytes.length, count, ...how }
    // The second buffer is never there: it is where the numbers would be if they weren't packed.
    const unpacked = { buffer: 1, byteOffset: unpackedEnd, byteLength: numbers.length }
    // Three bytes of a normal are followed by one that isn't used.
    if (what === "normals") Object.assign(unpacked, { byteStride: how.byteStride })
    Object.assign(accessor, { bufferView: bufferViews.length, count })
    bufferViews.push({ ...unpacked, extensions: { [PACKED]: extension } })
    packed.push(bytes, filler(bytes))
    end += bytes.length + filler(bytes).length
    unpackedEnd += numbers.length
  }

  /** Parts that are alike can share their numbers, so each one gets a copy to pack. */
  const accessors: Accessor[] = []
  const copied = (i: number) => accessors.push({ ...gltf.accessors[i]! }) - 1

  for (const primitive of gltf.meshes.flatMap(({ primitives }) => primitives)) {
    const { attributes, material } = primitive
    primitive.indices = copied(primitive.indices)
    const order = accessors[primitive.indices]!
    const triangles = Uint32Array.from(new (order.componentType === SHORT ? Uint16Array : Uint32Array)(bytesOf(order)))
    const isInOrder = SEE_THROUGH.has(gltf.materials[material]!.name)
    // Neighbours beside each other pack better. This gives each corner another number, in `triangles` too.
    const [renumbered, count] = MeshoptEncoder.reorderMesh(triangles, !isInOrder, true)
    order.componentType = LONG
    put(order, new Uint8Array(triangles.buffer), "indices")
    for (const [name, i] of Object.entries(attributes)) {
      attributes[name] = copied(i)
      const accessor = accessors[attributes[name]]!
      const values = new Float32Array(bytesOf(accessor))
      if (name === "NORMAL") {
        const directions = new Int8Array(4 * count)
        for (const [k, corner] of renumbered.entries())
          if (corner < count) directions.set(folded(values.subarray(3 * k, 3 * k + 3)), 4 * corner)
        Object.assign(accessor, { componentType: BYTE, normalized: true })
        put(accessor, new Uint8Array(directions.buffer), "normals")
        continue
      }
      const halvings = HALVINGS[name]!
      const numbers = new Uint32Array(3 * count)
      // A whole number and how often to halve it, which gives exactly the same number again.
      for (const [k, value] of values.entries())
        numbers[3 * renumbered[Math.floor(k / 3)]! + (k % 3)] =
          (-halvings << 24) | (Math.round(value * 2 ** halvings) & 0xffffff)
      put(accessor, new Uint8Array(numbers.buffer), "vectors")
    }
  }
  const text = JSON.stringify({
    ...gltf,
    accessors,
    extensionsUsed: [PACKED],
    extensionsRequired: [PACKED],
    bufferViews,
    buffers: [{ byteLength: end }, { byteLength: unpackedEnd, extensions: { [PACKED]: { fallback: true } } }],
  })
  const description = Buffer.from(text.padEnd(text.length + (-Buffer.byteLength(text) & 3)))
  const all = Buffer.concat([file.subarray(0, 12), chunk("JSON", description), chunk("BIN\0", Buffer.concat(packed))])
  all.writeUInt32LE(all.length, 8)
  return all
}

await MeshoptEncoder.ready
for (const path of globSync("src/models/**/rooms/*.glb")) {
  const file = readFileSync(path)
  if (file.includes(PACKED)) continue
  const smaller = pack(file)
  writeFileSync(path, smaller)
  console.log(`PACKED ${path}: ${Math.round(file.length / 1000)} to ${Math.round(smaller.length / 1000)} KB`)
}
