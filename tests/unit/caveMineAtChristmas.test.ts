import * as THREE from "three"
import { expect, test, vi } from "vitest"
import { loadRoom } from "../../src/render/assets"
import { Bits } from "../../src/render/held"
import { addRoomParts } from "../../src/render/roomParts"
import { ROOMS } from "../../src/sim/rooms"
import { Visitors } from "../../src/sim/visitors"
import { loadFromDisk } from "./glb"
import { seedChance } from "./luck"

vi.mock("../../src/christmas", () => ({ CHRISTMAS: true }))

test("at Christmas, when all wear Santa hats in the Cave Mine, the helmets stay in the trough", async () => {
  loadFromDisk()
  seedChance()
  const { plan } = await loadRoom("caveMine")
  const visitors = new Visitors(plan, ROOMS.caveMine!)
  const [bits, color] = [new Bits(400), new THREE.Color()]
  const [helmets, poses] = [new Set<number>(), new Set<string>()]
  for (let time = 0; time < 600; time += 0.1) {
    visitors.advance(0.1)
    bits.clear()
    addRoomParts(bits, "caveMine", visitors.clock, visitors)
    const lamps = bits.meshes.flatMap((mesh) =>
      Array.from({ length: mesh.count }, (_, i) => (mesh.getColorAt(i, color), color.getHex())),
    )
    helmets.add(lamps.filter((each) => each === 0xfff3c0).length)
    for (const { rest, outing } of visitors.all)
      if (rest && outing!.hangout.key.startsWith("helmet ")) poses.add(rest.pose)
  }
  expect([...helmets]).toEqual([19])
  expect([...poses]).toEqual(["stand"])
})
