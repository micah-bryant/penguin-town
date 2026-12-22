import * as THREE from "three"
import { BEACH, coastRadius, SEA_LEVEL } from "../sim/coast"
import { createMountains } from "./mountains"

const OUTLINE_POINTS = 256
const SNOW_RINGS = 7

const SNOW = new THREE.Color(0xf4faff)
const SNOW_SHADE = new THREE.Color(0xdcedf9)

interface Ring {
  /** How far beyond the edge of the snow, or from the middle of the island if `round`. */
  out: number
  y: number
  /** Left out where it is snow, which has its own shade everywhere. */
  color?: number | undefined
  round?: true
}

/** From the snow, over its shaded edge, to the ice under water. */
const BEACH_COLORS = [undefined, 0xe3ecf6, 0xa9bfd6, 0x9cc4d8]
const COAST_RINGS = BEACH.map(([out, y], i): Ring => ({ out, y, color: BEACH_COLORS[i] }))
/**
 * The water, pale where it is shallow by the beach and deeper further out, then the open sea to the horizon. It starts
 * under the beach, so there is no gap between them.
 */
const SEA_RINGS: Ring[] = [
  { out: 0.2, y: SEA_LEVEL, color: 0xc3f0f0 },
  { out: 0.9, y: SEA_LEVEL, color: 0xa4e6ec },
  { out: 2.6, y: SEA_LEVEL, color: 0x62bfe6 },
  { out: 5, y: SEA_LEVEL, color: 0x3f9fd8 },
  { out: 400, y: SEA_LEVEL, color: 0x3f9fd8, round: true },
]

/** Colors the snow at a point, with soft drifts of shade. */
function shadeSnow(color: THREE.Color, x: number, z: number): THREE.Color {
  const waves = Math.sin(x * 0.45 + Math.sin(z * 0.3) * 1.6) + Math.sin(z * 0.6 + Math.sin(x * 0.25) * 2)
  return color.lerpColors(SNOW, SNOW_SHADE, THREE.MathUtils.smoothstep(waves, -0.4, 2))
}

function createSnow(): THREE.Mesh {
  const geometry = new THREE.RingGeometry(0, 1, OUTLINE_POINTS, SNOW_RINGS).rotateX(-Math.PI / 2)
  const position = geometry.getAttribute("position")
  const colors = new Float32Array(position.count * 3)
  const color = new THREE.Color()
  for (let i = 0; i < position.count; i++) {
    // Stretch the unit disc out to the coastline.
    const radius = coastRadius(Math.atan2(position.getZ(i), position.getX(i)))
    const x = position.getX(i) * radius
    const z = position.getZ(i) * radius
    position.setXYZ(i, x, 0, z)
    shadeSnow(color, x, z).toArray(colors, i * 3)
  }
  geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3))
  const snow = new THREE.Mesh(geometry, new THREE.MeshLambertMaterial({ vertexColors: true }))
  snow.receiveShadow = true
  return snow
}

/** Bands that follow the coastline all the way round, from one ring to the next. */
function createRings(rings: readonly Ring[]): THREE.Mesh {
  const positions: number[] = []
  const colors: number[] = []
  const color = new THREE.Color()

  const vertex = (index: number, ring: Ring) => {
    const angle = (index / OUTLINE_POINTS) * Math.PI * 2
    const radius = ring.round ? ring.out : coastRadius(angle) + ring.out
    const x = Math.cos(angle) * radius
    const z = Math.sin(angle) * radius
    positions.push(x, ring.y, z)
    if (ring.color === undefined) shadeSnow(color, x, z)
    else color.set(ring.color)
    color.toArray(colors, colors.length)
  }

  for (let i = 0; i < OUTLINE_POINTS; i++) {
    for (let r = 1; r < rings.length; r++) {
      const inner = rings[r - 1]!
      const outer = rings[r]!
      vertex(i, inner)
      vertex(i + 1, inner)
      vertex(i + 1, outer)
      vertex(i, inner)
      vertex(i + 1, outer)
      vertex(i, outer)
    }
  }

  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3))
  geometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3))
  geometry.computeVertexNormals() // unshared vertices, so every face stays flat
  return new THREE.Mesh(geometry, new THREE.MeshLambertMaterial({ vertexColors: true }))
}

export function createIsland(): THREE.Group {
  return new THREE.Group().add(createSnow(), createRings(COAST_RINGS), createRings(SEA_RINGS), createMountains())
}
