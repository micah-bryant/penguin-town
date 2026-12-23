import * as THREE from "three"

// The sun, and the shadows it casts. The shadow map keeps its size, and covers only as much of the ground as is in the
// picture. So from close by shadows are sharp, and from far off it still reaches all over the island without taking more
// memory. From where the view starts, a dot of the map is about as large as one of an ordinary screen.

/** The part of a view where things cast shadows, in tiles from its middle as the sun sees it. Beyond it there are none. */
export interface Shadows {
  left: number
  right: number
  bottom: number
  top: number
  /** How many dots the shadow map has for each tile when it covers all of that. */
  sharpness: number
  /** Where the sun is, seen from the middle. */
  sun: readonly [x: number, y: number, z: number]
  /** How many dots of the map the edges of shadows are blurred over. */
  softness: number
  /** What is to be seen there: how far it goes from the middle to every side, and how high. All of it, if left out. */
  within?: { reach: number; high: number }
}

type Area = Pick<Shadows, "left" | "right" | "bottom" | "top">

/** Where the island's sun is. */
export const SUN = [-22, 36, 18] as const
/** How near to the sun and how far from it things cast shadows. */
export const SUN_REACH = { near: 1, far: 100 }
/** All that stands on the island or goes about on it fits in this. No shadow is seen on the sea, so the boat goes beyond. */
export const ISLAND_SHADOWS: Shadows = {
  left: -36,
  right: 38,
  bottom: -29,
  top: 45,
  sharpness: 17,
  sun: SUN,
  softness: 1,
  within: { reach: 47, high: 7.5 },
}
/**
 * Rooms are small, so their shadows can be sharper than the island's. Their sun comes from high up in front, where the wall
 * is left out, so that the side walls don't shade the floor.
 */
export const ROOM_SHADOWS: Shadows = {
  left: -9.75,
  right: 9.75,
  bottom: -9.75,
  top: 9.75,
  sharpness: 52.5,
  sun: [-8, 36, 20],
  softness: 2.5,
}

/**
 * The shares of the whole that the map covers at closer looks, so that its sharpness changes only now and then rather
 * than with every step of the camera.
 */
const SHARES = [0.2, 0.28, 0.4, 0.56, 0.75, 1]

/** Turns points on the island into points as the sun sees them. */
const SEEN_BY_SUN = new THREE.Matrix4()
  .lookAt(new THREE.Vector3(...SUN), new THREE.Vector3(), new THREE.Vector3(0, 1, 0))
  .setPosition(...SUN)
  .invert()

/** The corners of a box, one for each of the numbers 0 to 7, whose bits say on which side it is each way. */
const CORNERS = Array.from({ length: 8 }, (_, i) => [i & 1, (i >> 1) & 1, (i >> 2) & 1].map((side) => side * 2 - 1))
/** The edges between them: the pairs that differ in one bit. */
const EDGES = CORNERS.flatMap((_, i) => [1, 2, 4].flatMap((bit) => (i & bit ? [] : [[i, i | bit] as const])))

const frustum = new THREE.Frustum()
const seen = new THREE.Matrix4()
const box = new THREE.Box3()
const walls = Array.from({ length: 6 }, () => new THREE.Plane())
const [sightCorners, boxCorners] = [0, 1].map(() => CORNERS.map(() => new THREE.Vector3())) as [
  THREE.Vector3[],
  THREE.Vector3[],
]
const [from, to] = [new THREE.Vector3(), new THREE.Vector3()]

/** Adds to the box what the sun sees of the edges between corners that is on the inner side of all planes. */
function addInside(corners: readonly THREE.Vector3[], planes: readonly THREE.Plane[]) {
  for (const [a, b] of EDGES) {
    let [start, end] = [0, 1]
    for (const plane of planes) {
      const [near, far] = [plane.distanceToPoint(corners[a]!), plane.distanceToPoint(corners[b]!)]
      if (near < 0 && far < 0) start = Infinity
      else if (near < 0) start = Math.max(start, near / (near - far))
      else if (far < 0) end = Math.min(end, near / (near - far))
    }
    if (start > end) continue
    for (const share of [start, end])
      box.expandByPoint(from.lerpVectors(corners[a]!, corners[b]!, share).applyMatrix4(SEEN_BY_SUN))
  }
}

/**
 * The area that the shadow map has to cover for a camera, as the sun sees it: the smallest share of the whole that holds
 * all the ground in the picture. It moves by whole dots of the map, so that the edges of shadows don't crawl.
 */
export function shadowArea(camera: THREE.Camera, shadows: Shadows, area: Area): Area {
  const { left, right, bottom, top, sharpness, within } = shadows
  Object.assign(area, { left, right, bottom, top })
  if (!within) return area
  // What is in the picture is where the camera's sight and the box round all there is overlap. The corners of that are
  // on an edge of the one or the other.
  const { reach, high } = within
  frustum.setFromProjectionMatrix(seen.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse))
  seen.invert()
  for (const [i, [x, y, z]] of CORNERS.entries()) {
    sightCorners[i]!.set(x!, y!, z!).applyMatrix4(seen)
    boxCorners[i]!.set(x! * reach, y! < 0 ? -0.5 : high, z! * reach)
  }
  for (const [i, wall] of walls.entries()) {
    const [axis, side] = [i >> 1, i & 1 ? 1 : -1]
    wall.normal.set(0, 0, 0).setComponent(axis, -side)
    wall.constant = boxCorners[side > 0 ? 7 : 0]!.getComponent(axis) * side
  }
  box.makeEmpty()
  addInside(sightCorners, walls)
  addInside(boxCorners, frustum.planes)
  if (box.isEmpty()) return area
  from.set(left, bottom, 0).max(box.min)
  to.set(right, top, 0).min(box.max)
  const [wide, tall] = [right - left, top - bottom]
  const share = SHARES.find((each) => to.x - from.x < wide * each - 1 && to.y - from.y < tall * each - 1) ?? 1
  if (share === 1) return area
  const dot = share / sharpness
  area.left = Math.round((from.x + to.x - wide * share) / 2 / dot) * dot
  area.bottom = Math.round((from.y + to.y - tall * share) / 2 / dot) * dot
  area.right = area.left + wide * share
  area.top = area.bottom + tall * share
  return area
}

/** A sun, whose shadow map has one size for good. */
export function createSun(shadows: Shadows): THREE.DirectionalLight {
  const sun = new THREE.DirectionalLight(0xfffaf2)
  sun.position.set(...shadows.sun)
  sun.castShadow = true
  sun.shadow.radius = shadows.softness
  const { left, right, bottom, top, sharpness } = shadows
  sun.shadow.mapSize.set(Math.round((right - left) * sharpness), Math.round((top - bottom) * sharpness))
  Object.assign(sun.shadow.camera, SUN_REACH)
  cover(sun, { left, right, bottom, top })
  return sun
}

/** Makes the map cover an area. */
function cover({ shadow }: THREE.DirectionalLight, area: Area) {
  Object.assign(shadow.camera, area).updateProjectionMatrix()
  // Somewhat farther than the blur reaches, or surfaces would shade themselves.
  shadow.normalBias = ((0.7 + shadow.radius) * (area.right - area.left)) / shadow.mapSize.x
}

/** Paint and other thin layers less than this over a surface on the island cast no shadow on it, from close by too. */
const THIN = 0.07
const area: Area = { left: 0, right: 0, bottom: 0, top: 0 }

/** Makes a sun's shadow map cover what a camera sees. */
export function followWithShadows(sun: THREE.DirectionalLight, camera: THREE.Camera, shadows: Shadows) {
  if (!shadows.within) return
  cover(sun, shadowArea(camera, shadows, area))
  sun.shadow.normalBias = Math.max(THIN, sun.shadow.normalBias)
}

/**
 * Makes a light's shadow map as three.js would, but with 3 bytes a dot instead of 8: two for the distance from the sun,
 * and one for a color that must exist but is never read.
 */
export function makeShadowMap({ shadow }: THREE.DirectionalLight) {
  const { x, y } = shadow.mapSize
  const depthTexture = new THREE.DepthTexture(x, y, THREE.UnsignedShortType)
  depthTexture.compareFunction = THREE.LessEqualCompare
  depthTexture.minFilter = depthTexture.magFilter = THREE.LinearFilter
  shadow.map = new THREE.WebGLRenderTarget(x, y, { format: THREE.RedFormat, depthTexture })
}

/** Lets go of a light's shadow map. The next picture makes it again. */
export function freeShadowMap({ shadow }: THREE.DirectionalLight) {
  shadow.map?.depthTexture?.dispose()
  shadow.dispose()
  shadow.map = null
}
