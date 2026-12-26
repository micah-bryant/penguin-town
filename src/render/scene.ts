import * as THREE from "three"
import { MapControls } from "three/addons/controls/MapControls.js"
import { createSun, followWithShadows, freeShadowMap, makeShadowMap, type Shadows } from "./shadows"

/** The island's starting view. Browser tests use the same numbers to work out where tiles are on screen. */
export const START_VIEW = {
  fov: 35,
  near: 1,
  far: 500,
  position: [0, 54, 69],
  target: [0, 0, 4], // a little south of the middle, which is nearer and looks larger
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
 * With reduced motion nothing moves by itself, so a still view is drawn again after any input, and otherwise only after
 * this many seconds, for the minute on the Snow Forts' clock.
 */
const STILL_FOR = 5
/**
 * At least this many milliseconds from one picture to the next, so a screen that shows 120 a second gets 60, which is
 * half the work for a phone. Screens of up to 100 get every one: leaving some of those out would make motion uneven.
 */
const SHORTEST_GAP = 9.5
/** Input that may change what is shown, by moving the view. */
const INPUT = ["pointerdown", "pointermove", "pointerup", "wheel", "keydown", "keyup"] as const

let isBehindAGame = false
/** Makes every view draw less often while a game is open in front of it, and as often as it can again when none is. */
export function setBehindAGame(isBehind: boolean) {
  isBehindAGame = isBehind
}

/** Whether it is time for the next picture, so many milliseconds after the last. */
export function isDue(gap: number, { isStill = false, isBehind = false } = {}): boolean {
  if (isStill) return gap >= 1000 * STILL_FOR
  return gap >= (isBehind ? 1000 / BEHIND_A_GAME : SHORTEST_GAP)
}

interface ViewOptions {
  /** How far from the middle the point being looked at can move. */
  reach: number
  shadows: Shadows
  /** How bright it is, unless only lamps shine. */
  light: Light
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
  /** Colors the sky, or gives it its usual color back. */
  setSky(color?: number): void
  /** Whether only lamps shine, and hardly any sun. */
  setDark(isDark: boolean): void
  /** Draws again soon, even when nothing moves. Call when something changed that isn't from the player's input. */
  refresh(): void
  /** Stops drawing, and frees the shadow map, which the next picture makes again. */
  stop(): void
}

/** How bright the light from all round and the sun are, and the color of what comes back up from the ground. */
interface Light {
  sky: number
  ground: number
  sun: number
}
export const DAYLIGHT: Light = { sky: 1.6, ground: 0xc4dcf0, sun: 1.75 }
/** Rooms are lit more evenly, or their walls would be far darker than the same color on the floor. */
export const ROOMLIGHT: Light = { sky: 2.15, ground: 0xf2f0ec, sun: 1.1 }
/** Where only lamps shine. */
const LAMPLIGHT: Light = { sky: 2.2, ground: 0xf0ecf4, sun: 0.6 }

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
  const background = (scene.background = new THREE.Color(SKY))
  scene.fog = new THREE.Fog(SKY, 160, 360)
  const sun = createSun(options.shadows)
  const sky = new THREE.HemisphereLight()
  const setDark = (isDark: boolean) => {
    const light = isDark ? LAMPLIGHT : options.light
    sky.intensity = light.sky
    sky.groundColor.set(light.ground)
    sun.intensity = light.sun
  }
  setDark(false)
  scene.add(sky, sun)

  const camera = new THREE.PerspectiveCamera(START_VIEW.fov, 1, START_VIEW.near, START_VIEW.far)
  camera.position.set(...START_VIEW.position)
  const controls = createControls(camera, canvas, options)
  controls.target.set(...START_VIEW.target)

  const draw = () => {
    if (!sun.shadow.map) makeShadowMap(sun)
    camera.updateMatrixWorld()
    followWithShadows(sun, camera, options.shadows)
    renderer.render(scene, camera)
  }

  const isStill = matchMedia("(prefers-reduced-motion: reduce)").matches // read once, as the rest of the game does
  let hasInput = true
  let isRunning = false
  const noteInput = () => void (hasInput = true)
  for (const type of INPUT) window.addEventListener(type, noteInput, { passive: true })
  controls.addEventListener("change", noteInput)
  canvas.addEventListener("webglcontextrestored", noteInput) // a phone can take the graphics away for a while

  new ResizeObserver(() => {
    noteInput()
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
    draw() // resizing clears the canvas, which would flash
    // A stopped view, such as the island while a room is open, keeps no shadow map, even when the phone is turned.
    if (!isRunning) freeShadowMap(sun)
  }).observe(canvas)

  return {
    scene,
    camera,
    controls,
    renderer,
    refresh: noteInput,
    setSky: (color = SKY) => void background.set(color),
    setDark,
    start(update) {
      isRunning = true
      let last = performance.now()
      noteInput() // the first picture is drawn at once
      // `now` is when the browser began this picture. It is steadier than the clock, which also counts the wait to run.
      renderer.setAnimationLoop((now) => {
        if (!isDue(now - last, { isStill: isStill && !hasInput, isBehind: isBehindAGame })) return
        // The camera first, since what is in view and where doors are shown follow from it.
        controls.update()
        camera.updateMatrixWorld()
        hasInput = false
        update((now - last) / 1000)
        last = now
        draw()
      })
    },
    stop() {
      isRunning = false
      renderer.setAnimationLoop(null)
      freeShadowMap(sun)
    },
  }
}
