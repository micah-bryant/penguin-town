import * as THREE from "three"
import { MapControls } from "three/addons/controls/MapControls.js"

/** The island's starting view. Browser tests use the same numbers to work out where tiles are on screen. */
export const START_VIEW = {
  fov: 35,
  near: 1,
  far: 500,
  position: [0, 38, 49.5],
  target: [0, 0, 3], // a little south of the middle, so that the build menu doesn't cover the coast
} as const

/** Longer frames, as after a hidden tab, count as this many seconds, so nothing leaps away. */
export const LONGEST_STEP = 0.5

const SKY = 0xbfe6f8
const MAX_PIXEL_RATIO = 2
/**
 * Pictures a second of whatever is behind an open game. It is only glimpsed round the edges, so a few are enough, and
 * the game and a phone's battery get the rest.
 */
const BEHIND_A_GAME = 10
/**
 * With reduced motion nothing moves by itself, so a still view is drawn again at once after any input, and otherwise
 * only this many times a second, to catch the rest: the clock's minute, or an island loaded from a file or changed in
 * another tab.
 */
const STILL_REDRAWS = 4
/** Input that may change what is shown, such as a picked building or the preview under the pointer. */
const INPUT = ["pointerdown", "pointermove", "pointerup", "wheel", "keydown", "keyup"] as const

let isBehindAGame = false
/** Makes every view draw less often while a game is open in front of it, and as often as it can again when none is. */
export function setBehindAGame(isBehind: boolean) {
  isBehindAGame = isBehind
}

interface ViewOptions {
  /** How far from the middle the point being looked at can move. Shadows reach half as far again. */
  reach: number
  /** How many dots the shadow map has across. Fewer make shadows blurrier and take less memory. */
  shadowSize: number
  /** The closest and farthest the camera can get. */
  distances: readonly [min: number, max: number]
  /** How far the camera can go around to either side, in degrees. All the way if left out. */
  sideways?: number
  /** Where arrow keys are listened for. */
  keys: Window | HTMLElement
}

export interface View {
  scene: THREE.Scene
  camera: THREE.PerspectiveCamera
  controls: MapControls
  renderer: THREE.WebGLRenderer
  /** Calls `update` before drawing each frame, with the seconds since the last one. */
  start(update: (seconds: number) => void): void
  /** Stops drawing, and frees the shadow map, which the next picture makes again. */
  stop(): void
}

function addLights(scene: THREE.Scene, reach: number, shadowSize: number): THREE.DirectionalLight {
  scene.add(new THREE.HemisphereLight(0xffffff, 0xc4dcf0, 1.6))

  const sun = new THREE.DirectionalLight(0xfffaf2, 1.75)
  sun.position.set(-22, 36, 18)
  sun.castShadow = true
  sun.shadow.mapSize.set(shadowSize, shadowSize)
  sun.shadow.normalBias = (1.7 * (2 * reach)) / shadowSize // 1.7 times as far as each dot of the shadow map covers
  Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 1, far: 90 })
  scene.add(sun)
  return sun
}

/** Lets go of a light's shadow map, as three.js does when it needs another. The next picture makes it again. */
function freeShadowMap({ shadow }: THREE.DirectionalLight) {
  shadow.map?.depthTexture?.dispose()
  shadow.dispose()
  shadow.map = null
}

function createControls(camera: THREE.PerspectiveCamera, canvas: HTMLCanvasElement, options: ViewOptions) {
  const { reach, distances, sideways = Infinity, keys } = options
  const controls = new MapControls(camera, canvas)
  controls.enableDamping = !matchMedia("(prefers-reduced-motion: reduce)").matches
  controls.dampingFactor = 0.12
  ;[controls.minDistance, controls.maxDistance] = distances
  controls.minAzimuthAngle = THREE.MathUtils.degToRad(-sideways)
  controls.maxAzimuthAngle = THREE.MathUtils.degToRad(sideways)
  controls.maxPolarAngle = THREE.MathUtils.degToRad(76) // never reaches the ground
  controls.keyPanSpeed = 20
  // Leave browser shortcuts such as Alt+Left alone; the controls would treat them as panning.
  keys.addEventListener(
    "keydown",
    (event) => {
      if (event instanceof KeyboardEvent && (event.altKey || event.metaKey)) event.stopImmediatePropagation()
    },
    { capture: true },
  )
  controls.listenToKeyEvents(keys)

  // Keep the point being looked at within reach, moving the camera by the same amount.
  const before = new THREE.Vector3()
  controls.addEventListener("change", () => {
    before.copy(controls.target)
    controls.target.x = THREE.MathUtils.clamp(before.x, -reach, reach)
    controls.target.z = THREE.MathUtils.clamp(before.z, -reach, reach)
    camera.position.add(controls.target).sub(before)
  })
  return controls
}

/** Throws if the browser can't provide WebGL. */
export function createView(canvas: HTMLCanvasElement, options: ViewOptions): View {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true })
  renderer.shadowMap.enabled = true

  const scene = new THREE.Scene()
  scene.background = new THREE.Color(SKY)
  scene.fog = new THREE.Fog(SKY, 115, 260)
  const sun = addLights(scene, options.reach * 1.5, options.shadowSize)

  const camera = new THREE.PerspectiveCamera(START_VIEW.fov, 1, START_VIEW.near, START_VIEW.far)
  camera.position.set(...START_VIEW.position)
  const controls = createControls(camera, canvas, options)
  controls.target.set(...START_VIEW.target)

  const isStill = matchMedia("(prefers-reduced-motion: reduce)").matches // read once, as the rest of the game does
  let hasInput = true
  let isRunning = false
  const noteInput = () => (hasInput = true)
  for (const type of INPUT) window.addEventListener(type, noteInput, { passive: true })
  controls.addEventListener("change", noteInput)

  new ResizeObserver(() => {
    const { clientWidth: width, clientHeight: height } = canvas
    // Hidden, as a room is between visits: its drawing buffer can go until it shows again and is sized here once more.
    if (width === 0 || height === 0) {
      renderer.setSize(1, 1, false)
      return
    }
    renderer.setPixelRatio(Math.min(devicePixelRatio, MAX_PIXEL_RATIO))
    renderer.setSize(width, height, false)
    camera.aspect = width / height
    camera.updateProjectionMatrix()
    renderer.render(scene, camera) // resizing clears the canvas, which would flash
    // A stopped view, such as the island while a room is open, keeps no shadow map, even when the phone is turned.
    if (!isRunning) freeShadowMap(sun)
  }).observe(canvas)

  return {
    scene,
    camera,
    controls,
    renderer,
    start(update) {
      isRunning = true
      let last = performance.now()
      hasInput = true // the first picture is drawn at once
      renderer.setAnimationLoop(() => {
        const now = performance.now()
        if (isBehindAGame && now - last < 1000 / BEHIND_A_GAME) return
        if (isStill && !hasInput && now - last < 1000 / STILL_REDRAWS) return
        hasInput = false
        update((now - last) / 1000)
        last = now
        controls.update()
        renderer.render(scene, camera)
      })
    },
    stop() {
      isRunning = false
      renderer.setAnimationLoop(null)
      freeShadowMap(sun)
    },
  }
}
