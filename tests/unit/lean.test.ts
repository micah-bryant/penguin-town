import * as THREE from "three"
import { expect, test } from "vitest"
import type { Limb } from "../../src/render/assets"
import { leaning, PenguinLayer, standOn } from "../../src/render/penguins"
import { PropLayer } from "../../src/render/props"
import type { Rotation } from "../../src/sim/grid"
import { type Direction, type Hangout, hangoutsAt, type Step } from "../../src/sim/outdoors"
import { Walkers } from "../../src/sim/walkers"
import { trianglesOf } from "./glb"
import { atTheMiddle, hangoutsByEveryWay, pathOf, riding } from "./walks"

// Penguins riding a tube or a board lean to stand square on the ramp or slope under them.

const UP: Direction = { x: 0, y: 1, z: 0 }
const PLACES = ["skatePark", "sledMountain"] as const
const vector = ({ x, y, z }: Direction) => new THREE.Vector3(x, y, z)

/** How far a rider may be off the surface it rides, either way. */
const NEAR = 0.05
/** How far above its feet a rider looks for the surface under it, back along the way it faces. */
const LOOK = 0.3

test.each(PLACES)("riders at the %s keep to the surface they ride, neither sinking in nor floating", (type) => {
  const triangles = trianglesOf(type).map((corners) => corners.map((corner) => new THREE.Vector3(...corner)))
  const checked = new Set<string>()
  const off = new Map<string, number>()
  for (const hangout of hangoutsByEveryWay(atTheMiddle(type))) {
    const path = pathOf(hangout)
    for (const [i, a] of path.slice(0, -1).entries()) {
      const b = path[i + 1]!
      const leg = JSON.stringify([a, b])
      if (!riding(b) || checked.has(leg)) continue
      checked.add(leg)
      for (const share of [0.25, 0.5, 0.75, 1]) {
        const normal = vector(a.normal ?? UP)
          .lerp(vector(b.normal ?? UP), share)
          .normalize()
        const feet = vector(a).lerp(vector(b), share)
        const ray = new THREE.Ray(feet.clone().addScaledVector(normal, LOOK), normal.clone().negate())
        // The snow round a place is the island's, at 0, rather than its model's.
        let below = normal.y > 0 ? ray.origin.y / normal.y : Infinity
        for (const [p, q, r] of triangles)
          below = Math.min(
            below,
            ray.intersectTriangle(p!, q!, r!, false, new THREE.Vector3())?.distanceTo(ray.origin) ?? Infinity,
          )
        const gap = below - LOOK
        if (Math.abs(gap) > NEAR) off.set(`${leg} at ${share}`, Math.round(gap * 1000) / 1000)
      }
    }
  }
  expect(checked.size).toBeGreaterThan(10)
  expect(Object.fromEntries(off)).toEqual({})
})

test.each(PLACES)("the way the surface faces turns with the %s", (type) => {
  const normals = (rotation: Rotation) =>
    hangoutsAt([{ id: 1, type, x: 10, z: 10, rotation }], () => true).flatMap(({ steps }) =>
      steps.flatMap(({ normal }) => (normal ? [vector(normal)] : [])),
    )
  const unturned = normals(0)
  expect(unturned.length).toBeGreaterThan(0)
  for (const rotation of [1, 2, 3] as const) {
    const turned = normals(rotation)
    expect(turned).toHaveLength(unturned.length)
    for (const [i, normal] of turned.entries()) {
      const expected = unturned[i]!.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), (rotation * Math.PI) / 2)
      expect(normal.distanceTo(expected)).toBeLessThan(1e-9)
    }
  }
})

test("a penguin leans from the way one surface faces to the next, and stands upright again after the ride", () => {
  const [left, right] = [
    { x: -0.6, y: 0.8, z: 0 },
    { x: 0.6, y: 0.8, z: 0 },
  ]
  const steps: Step[] = [
    { x: 0, y: 0, z: 0, stay: { pose: "wave", seconds: 0.01, heading: 0 } },
    { x: 1, y: 0, z: 0, normal: left },
    { x: 2, y: 0, z: 0, normal: right },
    { x: 3, y: 0, z: 0 },
  ]
  // Without a door, it goes round and round, starting on the stay.
  const ride: Hangout = { key: "ride", steps, pets: false }
  const walkers = new Walkers(4, () => 1)
  walkers.settle(1, [ride])
  const walker = walkers.all[0]!
  const leans = new Map<number, Direction[]>()
  for (let i = 0; i < 200; i++) {
    walkers.advance(0.05)
    if (!walker.rest) leans.set(walker.outing!.step, [walker.fromNormal, walker.toNormal])
  }
  expect(Object.fromEntries(leans)).toEqual({ 1: [UP, left], 2: [left, right], 3: [right, UP], 0: [UP, UP] })
})

test("half way from level snow to a wall facing right, a penguin leans half way, and a board lifts it off the wall", () => {
  const [normal, tilt] = [new THREE.Vector3(), new THREE.Quaternion()]
  const between = { fromNormal: UP, toNormal: { x: 1, y: 0, z: 0 }, progress: 0.5 }
  expect(leaning(between, normal, tilt)).toBe(tilt)
  const halfway = new THREE.Vector3(1, 1, 0).normalize()
  expect(normal.distanceTo(halfway)).toBeLessThan(1e-9)
  expect(new THREE.Vector3(0, 1, 0).applyQuaternion(tilt).distanceTo(halfway)).toBeLessThan(1e-9)

  const place = { x: 5, y: 1, z: 2, heading: 0 }
  standOn(place, normal.set(1, 0, 0), 0.1)
  expect(place).toEqual({ x: 5.1, y: 1, z: 2, heading: 0 })

  expect(leaning({ fromNormal: UP, toNormal: UP, progress: 0.5 }, normal, tilt)).toBeUndefined()
  expect(normal.toArray()).toEqual([0, 1, 0])
})

/** Where a point of the first one drawn ends up. */
const drawn = (mesh: THREE.InstancedMesh, x: number, y: number, z: number) => {
  const matrix = new THREE.Matrix4()
  mesh.getMatrixAt(0, matrix)
  return new THREE.Vector3(x, y, z)
    .applyMatrix4(matrix)
    .toArray()
    .map((value) => Math.round(value * 1e4) / 1e4)
}

test("penguins and what they ride lean square to the surface, about their feet", () => {
  const wall = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(1, 0, 0))
  const place = { x: 5, y: 1, z: 2, heading: Math.PI / 2, tilt: wall } // on a wall facing right, heading along it
  const part = { geometry: new THREE.BufferGeometry(), material: new THREE.MeshBasicMaterial() }
  const penguins = new PenguinLayer([{ name: "penguin", joint: new THREE.Vector3(), ...part } as Limb], 1, () => 1)
  penguins.place(0, place, "stand", 0, 0)
  const props = new PropLayer({ geometry: part.geometry, materials: [part.material] }, 1)
  props.add(place, { ahead: 0.5, up: 0.2 })
  const body = penguins.group.children[0] as THREE.InstancedMesh
  expect(drawn(body, 0, 0, 0)).toEqual([5, 1, 2]) // feet where it is
  expect(drawn(body, 0, 1, 0)).toEqual([6, 1, 2]) // head out from the wall
  expect(drawn(body, 0, 0, 1)).toEqual([5, 0, 2]) // facing along it
  expect(drawn(props.mesh, 0, 0, 0)).toEqual([5.2, 0.5, 2])
  expect(drawn(props.mesh, 0, 1, 0)).toEqual([6.2, 0.5, 2])
  expect(drawn(props.mesh, 0, 0, 1)).toEqual([5.2, -0.5, 2])
})
