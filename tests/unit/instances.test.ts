import * as THREE from "three"
import { expect, test, vi } from "vitest"
import { hasRoom, send } from "../../src/render/instances"

test("only the copies that are drawn are sent to the graphics chip, and nothing when there are none", () => {
  const mesh = new THREE.InstancedMesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial(), 100)
  mesh.setColorAt(0, new THREE.Color())
  const versions = () => [mesh.instanceMatrix.version, mesh.instanceColor!.version]
  const before = versions()
  mesh.count = 0
  send(mesh)
  expect(versions()).toEqual(before)
  expect(mesh.visible).toBe(false)
  for (const count of [7, 3]) {
    mesh.count = count
    send(mesh)
    expect(mesh.visible).toBe(true)
    expect(mesh.instanceMatrix.updateRanges).toEqual([{ start: 0, count: count * 16 }])
    expect(mesh.instanceColor!.updateRanges).toEqual([{ start: 0, count: count * 3 }])
  }
  expect(versions().every((version, i) => version > before[i]!)).toBe(true)
})

test("a full layer leaves the extra copies out, and says so once", () => {
  const said = vi.spyOn(console, "error").mockImplementation(() => {})
  const mesh = new THREE.InstancedMesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial(), 2)
  mesh.count = 1
  expect(hasRoom(mesh)).toBe(true)
  mesh.count = 2
  expect([hasRoom(mesh), hasRoom(mesh)]).toEqual([false, false])
  expect(said).toHaveBeenCalledOnce()
  said.mockRestore()
})
