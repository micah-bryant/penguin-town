// Packs the models of rooms, so that they download in less than half the time and look the same.
//   scripts/box.sh npm run pack:rooms
// blender/build_all.py runs this after it has built models. Rooms that are packed already stay as they are.
// The format is glTF's KHR_meshopt_compression, which three.js reads.
import { globSync, readFileSync, writeFileSync } from "node:fs"
import { MeshoptEncoder } from "meshoptimizer/encoder" // comes with @types/three

const PACKED = "KHR_meshopt_compression"
/** How often a whole number is halved to give those in a model: blender/compact.py rounds them to 1/4096 and so on. */
const HALVINGS: Record<string, number> = { POSITION: 12, NORMAL: 6, COLOR_0: 8 }
/** Things shine through this, so its triangles stay in order. */
const GLASS = "glass"
const [SHORT, LONG] = [5123, 5125] // glTF's names for whole numbers of 16 and 32 bits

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
  /** Gives an accessor these numbers, packed: so many of them for each triangle's corner. */
  function put(accessor: Accessor, numbers: Uint32Array, each: 1 | 3) {
    const [count, byteStride] = [numbers.length / each, 4 * each]
    const how = each === 1 ? { mode: "TRIANGLES" } : { mode: "ATTRIBUTES", filter: "EXPONENTIAL" }
    const bytes = MeshoptEncoder.encodeGltfBuffer(new Uint8Array(numbers.buffer), count, byteStride, how.mode, 1)
    const extension = { buffer: 0, byteOffset: end, byteLength: bytes.length, byteStride, count, ...how }
    // The second buffer is never there: it is where the numbers would be if they weren't packed.
    const unpacked = { buffer: 1, byteOffset: unpackedEnd, byteLength: numbers.byteLength }
    Object.assign(accessor, { bufferView: bufferViews.length, count })
    bufferViews.push({ ...unpacked, extensions: { [PACKED]: extension } })
    packed.push(bytes, filler(bytes))
    end += bytes.length + filler(bytes).length
    unpackedEnd += numbers.byteLength
  }

  for (const { attributes, indices, material } of gltf.meshes.flatMap(({ primitives }) => primitives)) {
    const order = gltf.accessors[indices]!
    const triangles = Uint32Array.from(new (order.componentType === SHORT ? Uint16Array : Uint32Array)(bytesOf(order)))
    const isInOrder = gltf.materials[material]!.name === GLASS
    // Neighbours beside each other pack better. This gives each corner another number, in `triangles` too.
    const [renumbered, count] = MeshoptEncoder.reorderMesh(triangles, !isInOrder, true)
    order.componentType = LONG
    put(order, triangles, 1)
    for (const [name, i] of Object.entries(attributes)) {
      const accessor = gltf.accessors[i]!
      const halvings = HALVINGS[name]!
      const numbers = new Uint32Array(3 * count)
      // A whole number and how often to halve it, which gives exactly the same number again.
      for (const [k, value] of new Float32Array(bytesOf(accessor)).entries())
        numbers[3 * renumbered[Math.floor(k / 3)]! + (k % 3)] =
          (-halvings << 24) | (Math.round(value * 2 ** halvings) & 0xffffff)
      put(accessor, numbers, 3)
    }
  }
  const text = JSON.stringify({
    ...gltf,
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
