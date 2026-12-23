import * as THREE from "three"
import { expect, test } from "vitest"
import { createIsland } from "../../src/render/island"
import { createMountains } from "../../src/render/mountains"
import { beyondSnow } from "../../src/sim/coast"
import { START_VIEW } from "../../src/render/scene"
import { distanceFrom, TOWN } from "../../src/sim/town"

test("the mountains stand in the sea to the north, clear of everything there, and are cheap to draw", () => {
  const mountains = createMountains()
  const position = mountains.geometry.getAttribute("position")
  expect(position.count / 3).toBeLessThan(900)
  expect(mountains.castShadow).toBe(false)
  const corner = new THREE.Vector3()
  for (let i = 0; i < position.count; i++) {
    const { x, z } = corner.fromBufferAttribute(position, i)
    expect(z).toBeLessThan(0)
    expect(beyondSnow(x, z)).toBeGreaterThan(3)
    expect(Math.min(...TOWN.map((thing) => distanceFrom(thing, [x, z])))).toBeGreaterThan(1)
  }
})

test("the mountains are seen from the south, where the view starts, and not from the north", () => {
  const mountains = createIsland().getObjectByName("mountains") as THREE.Mesh
  // From the shoulder of the highest one up to its top.
  for (const up of [4, 11, 21]) {
    const ray = new THREE.Raycaster(new THREE.Vector3(-8, up, 0), new THREE.Vector3(0, 0, -1))
    expect(ray.intersectObject(mountains)[0]?.point.z, `${up} high`).toBeGreaterThan(-83) // the side toward the island
  }
  const shader = { vertexShader: "#include <begin_vertex>", fragmentShader: "", uniforms: {} }
  ;(mountains.material as THREE.Material).onBeforeCompile(shader as never, undefined as never)
  const [, gone, there] = shader.vertexShader
    .match(/smoothstep\((-?[\d.]+), (-?[\d.]+), cameraPosition\.z\)/)!
    .map(Number)
  expect(shader.vertexShader).toMatch(/transformed\.y = mix\(transformed\.y, -1\.0, sunk\)/)
  expect(gone).toBeLessThan(there!)
  expect(there).toBeLessThan(START_VIEW.position[2])
})
