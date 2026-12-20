import { readFileSync } from "node:fs"
import { expect, test } from "vitest"
import { catalogEntry, OBJECT_TYPES } from "../../src/sim/catalog"

interface Gltf {
  accessors: { count: number; min?: number[]; max?: number[] }[]
  materials: { name: string }[]
  meshes: { primitives: { attributes: { POSITION: number }; indices: number; material: number }[] }[]
}

/** Reads the description at the start of a .glb file. */
function describeModel(name: string) {
  const file = readFileSync(`src/models/${name}.glb`)
  const { accessors, materials, meshes } = JSON.parse(file.toString("utf8", 20, 20 + file.readUInt32LE(12))) as Gltf
  const parts = meshes.flatMap((mesh) => mesh.primitives)
  const corners = parts.map((part) => accessors[part.attributes.POSITION]!)
  const edge = (axis: number, side: "min" | "max") => Math[side](...corners.map((corner) => corner[side]![axis]!))
  return {
    triangles: parts.reduce((sum, part) => sum + accessors[part.indices]!.count / 3, 0),
    materials: parts.map((part) => materials[part.material]!.name),
    reachX: Math.max(-edge(0, "min"), edge(0, "max")),
    reachZ: Math.max(-edge(2, "min"), edge(2, "max")),
    bottom: edge(1, "min"),
  }
}

test.each(OBJECT_TYPES)("the %s model fits its tiles, stands on the ground and stays light", (type) => {
  const { kind, width, depth } = catalogEntry(type)
  const model = describeModel(type)
  expect(model.reachX).toBeLessThanOrEqual(width / 2 + 0.005)
  expect(model.reachZ).toBeLessThanOrEqual(depth / 2 + 0.005)
  expect(Math.abs(model.bottom)).toBeLessThan(0.05)
  expect(model.triangles).toBeLessThanOrEqual(kind === "building" ? 4400 : 470)
  for (const material of model.materials) expect(["body", "glow"]).toContain(material)
})

test("the penguin has the part that takes its color", () => {
  expect(describeModel("penguin").materials).toContain("tint")
})
