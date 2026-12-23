import * as THREE from "three"
import { SEA_LEVEL } from "../sim/coast"

// The range behind the island to the north, as on the original's map: one row of overlapping peaks, with low white hills
// along its foot. It is only looked at: nothing goes there, and it takes no part in shadows.

interface Peak {
  x: number
  z: number
  height: number
  /** How far its foot reaches from its middle. */
  reach: number
  /** Slopes are blue-grey at 0 and lilac at 1. Hills have none of either: they are all snow. */
  lilac?: number
}

const PEAKS: readonly Peak[] = [
  { x: -66, z: -78, height: 11.5, reach: 18, lilac: 0.2 },
  { x: -45, z: -81, height: 16.7, reach: 20, lilac: 0 },
  { x: -28, z: -77, height: 12.0, reach: 17, lilac: 0.5 },
  { x: -8, z: -83, height: 24.1, reach: 21, lilac: 0 },
  { x: 10, z: -78, height: 16.1, reach: 18, lilac: 0.3 },
  { x: 28, z: -83, height: 18.9, reach: 20, lilac: 0.1 },
  { x: 45, z: -77, height: 12.6, reach: 17, lilac: 0.75 },
  { x: 63, z: -81, height: 15.5, reach: 20, lilac: 0 },
  { x: 83, z: -77, height: 9.8, reach: 17, lilac: 0.3 },
  { x: -74, z: -66, height: 4.8, reach: 14 },
  { x: -56, z: -63, height: 6.4, reach: 15 },
  { x: -36, z: -64, height: 4.8, reach: 15 },
  { x: -18, z: -63, height: 6.7, reach: 15 },
  { x: 0, z: -66, height: 4.5, reach: 15 },
  { x: 18, z: -64, height: 5.9, reach: 15 },
  { x: 36, z: -63, height: 7.0, reach: 15 },
  { x: 56, z: -64, height: 4.8, reach: 15 },
  { x: 76, z: -66, height: 5.9, reach: 15 },
  { x: 92, z: -70, height: 4.2, reach: 14 },
]

const SIDES = 9
type Triple = [THREE.Color, THREE.Color, THREE.Color]
const [BLUE, LILAC] = [new THREE.Color(0x9db0d2), new THREE.Color(0xb6aad6)]
const [BLUE_FOOT, LILAC_FOOT] = [new THREE.Color(0x8a9fc6), new THREE.Color(0xa497c8)]
const [CAP, HILL, HILL_FOOT] = [0xf7fbff, 0xeaf2fb, 0xd3e0f0].map((color) => new THREE.Color(color)) as Triple
/** Where the camera has to be, from north to south, for the range to be gone, and to be all there. */
const [GONE, THERE] = [-48, -38]

/** Always the same number from 0 to 1 for the same two. */
function chance(a: number, b: number): number {
  const mixed = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453
  return mixed - Math.floor(mixed)
}

/** Adds the faces of one peak: a jagged foot, a shoulder, an uneven edge of the snow, and a top to one side. */
function addPeak({ x, z, height, reach, lilac }: Peak, index: number, positions: number[], colors: number[]) {
  /** One corner of a ring: `out` as a share of the reach, `up` as a share of the height. */
  const corner = (ring: number, side: number, out: number, up: number, rough: number) => {
    const k = side % SIDES
    const angle = ((k + 0.5 * chance(index, k)) / SIDES) * Math.PI * 2
    // Every other corner stands out as a ridge.
    const share = out * (1 + (k % 2 ? 0.13 : -0.13)) * (1 + 0.16 * (chance(index + ring * 7, k) - 0.5))
    const higher = up + rough * (k % 2 ? -1 : 1) + rough * (chance(index + ring * 3, k + 20) - 0.5)
    return [x + Math.cos(angle) * reach * share, higher * height, z + Math.sin(angle) * reach * share]
  }
  const rings = [
    { out: 1, up: 0, rough: 0, color: lilac === undefined ? HILL_FOOT : BLUE_FOOT.clone().lerp(LILAC_FOOT, lilac) },
    { out: 0.6, up: 0.36, rough: 0.05, color: lilac === undefined ? HILL : BLUE.clone().lerp(LILAC, lilac) },
    { out: 0.3, up: 0.66, rough: 0.07, color: CAP },
  ].map(({ out, up, rough, color }, ring) => ({
    color,
    corners: Array.from({ length: SIDES + 1 }, (_, side) => {
      const [atX, atY, atZ] = corner(ring, side, out, up, rough) as [number, number, number]
      return [atX, ring === 0 ? SEA_LEVEL - 0.2 : atY, atZ]
    }),
  }))
  const top = [x + (chance(index, 50) - 0.5) * reach * 0.16, height, z]
  const face = (color: THREE.Color, ...corners: number[][]) => {
    for (const each of corners) {
      positions.push(...each)
      color.toArray(colors, colors.length)
    }
  }
  for (let side = 0; side < SIDES; side++) {
    for (const [ring, { corners, color }] of rings.entries()) {
      const [a, b] = [corners[side]!, corners[side + 1]!]
      const above = rings[ring + 1]?.corners
      if (above) face(color, a, above[side]!, b, b, above[side]!, above[side + 1]!)
      else face(color, a, top, b)
    }
  }
}

/**
 * All of the range in one shape. It sinks into the sea as the camera goes round to its far side, so that it never comes
 * between the camera and the island.
 */
export function createMountains(): THREE.Mesh {
  const [positions, colors]: [number[], number[]] = [[], []]
  for (const [index, each] of PEAKS.entries()) addPeak(each, index, positions, colors)
  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3))
  geometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3))
  geometry.computeVertexNormals() // unshared corners, so every face stays flat
  const material = new THREE.MeshLambertMaterial({ vertexColors: true })
  material.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader.replace(
      "#include <begin_vertex>",
      `#include <begin_vertex>
      float sunk = 1.0 - smoothstep(${GONE.toFixed(1)}, ${THERE.toFixed(1)}, cameraPosition.z);
      transformed.y = mix(transformed.y, -1.0, sunk);`,
    )
  }
  const mountains = new THREE.Mesh(geometry, material)
  mountains.name = "mountains"
  return mountains
}
