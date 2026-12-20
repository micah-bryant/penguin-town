import * as THREE from "three"
import { GRID_SIZE } from "../sim/grid"

const CORNER_RADIUS = 5
const EDGE_MARGIN = 2.5
const OUTLINE_POINTS = 128
const SNOW_RINGS = 14
const SEA_LEVEL = -1.7

const SNOW = new THREE.Color(0xf4faff)
const SNOW_SHADE = new THREE.Color(0xdcedf9)

/** Cross-section of the coast, from the snow edge down to below the waterline. */
const COAST_RINGS = [
  { out: 0, y: 0, color: 0xf4faff },
  { out: 0.5, y: -0.25, color: 0xeaf6ff },
  { out: 0.7, y: -0.9, color: 0xbfe3f7 },
  { out: 1.1, y: -1.5, color: 0x8ccbee },
  { out: 1.9, y: -2.4, color: 0x5fb0df },
]

/** Distance from the island's center to the snow edge in a direction. Always outside the grid. */
export function coastRadius(angle: number): number {
  const half = GRID_SIZE / 2 + EDGE_MARGIN
  const inner = half - CORNER_RADIUS
  const cos = Math.abs(Math.cos(angle))
  const sin = Math.abs(Math.sin(angle))

  // Rounded square: try the straight edge first, then the corner's arc.
  let radius = half / Math.max(cos, sin)
  if (radius * Math.min(cos, sin) > inner) {
    const toCorner = inner * (cos + sin)
    radius = toCorner + Math.sqrt(toCorner ** 2 - 2 * inner ** 2 + CORNER_RADIUS ** 2)
  }
  const wobble = Math.sin(angle * 5 + 1) + Math.sin(angle * 9 + 2.3) * 0.6 + Math.sin(angle * 17) * 0.3
  return radius + wobble * 0.35
}

/** Soft drifts: 0 is bright snow, 1 is the deepest shade. */
function driftShade(x: number, z: number): number {
  const waves = Math.sin(x * 0.45 + Math.sin(z * 0.3) * 1.6) + Math.sin(z * 0.6 + Math.sin(x * 0.25) * 2)
  return THREE.MathUtils.smoothstep(waves, -0.4, 2)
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
    color.lerpColors(SNOW, SNOW_SHADE, driftShade(x, z)).toArray(colors, i * 3)
  }
  geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3))
  const snow = new THREE.Mesh(geometry, new THREE.MeshLambertMaterial({ vertexColors: true }))
  snow.receiveShadow = true
  return snow
}

function createCoast(): THREE.Mesh {
  const positions: number[] = []
  const colors: number[] = []
  const color = new THREE.Color()

  const vertex = (index: number, ring: (typeof COAST_RINGS)[number]) => {
    const angle = (index / OUTLINE_POINTS) * Math.PI * 2
    const radius = coastRadius(angle) + ring.out
    positions.push(Math.cos(angle) * radius, ring.y, Math.sin(angle) * radius)
    color.set(ring.color).toArray(colors, colors.length)
  }

  for (let i = 0; i < OUTLINE_POINTS; i++) {
    for (let r = 1; r < COAST_RINGS.length; r++) {
      const upper = COAST_RINGS[r - 1]!
      const lower = COAST_RINGS[r]!
      vertex(i, upper)
      vertex(i + 1, upper)
      vertex(i + 1, lower)
      vertex(i, upper)
      vertex(i + 1, lower)
      vertex(i, lower)
    }
  }

  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3))
  geometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3))
  geometry.computeVertexNormals() // unshared vertices, so every face stays flat
  return new THREE.Mesh(geometry, new THREE.MeshLambertMaterial({ vertexColors: true }))
}

function createSea(): THREE.Mesh {
  const sea = new THREE.Mesh(
    new THREE.CircleGeometry(400, 48).rotateX(-Math.PI / 2),
    new THREE.MeshLambertMaterial({ color: 0x3f9fd8 }),
  )
  sea.position.y = SEA_LEVEL
  return sea
}

export function createIsland(): THREE.Group {
  return new THREE.Group().add(createSnow(), createCoast(), createSea())
}
