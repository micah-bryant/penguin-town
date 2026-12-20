import * as THREE from "three"
import { MapControls } from "three/addons/controls/MapControls.js"
import { GRID_SIZE } from "../sim/grid"

/** Starting view. Browser tests use the same numbers to work out where tiles are on screen. */
export const START_VIEW = {
  fov: 35,
  near: 1,
  far: 500,
  position: [0, 37, 45],
  target: [0, 0, 2],
} as const

const SKY = 0xbfe6f8
const MAX_PIXEL_RATIO = 2

export interface View {
  scene: THREE.Scene
  camera: THREE.PerspectiveCamera
  controls: MapControls
  renderer: THREE.WebGLRenderer
  /** Calls `update` before drawing each frame, with the seconds since the last one. */
  start(update: (seconds: number) => void): void
}

function addLights(scene: THREE.Scene) {
  scene.add(new THREE.HemisphereLight(0xffffff, 0xc4dcf0, 1.6))

  const sun = new THREE.DirectionalLight(0xfffaf2, 1.75)
  sun.position.set(-22, 36, 18)
  sun.castShadow = true
  sun.shadow.mapSize.set(2048, 2048)
  sun.shadow.normalBias = 0.04
  const reach = GRID_SIZE * 0.75
  Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 1, far: 90 })
  scene.add(sun)
}

function createControls(camera: THREE.PerspectiveCamera, canvas: HTMLCanvasElement) {
  const controls = new MapControls(camera, canvas)
  controls.target.set(...START_VIEW.target)
  controls.enableDamping = !matchMedia("(prefers-reduced-motion: reduce)").matches
  controls.dampingFactor = 0.12
  controls.minDistance = 8
  controls.maxDistance = 75
  controls.maxPolarAngle = THREE.MathUtils.degToRad(76) // never reaches the ground
  controls.keyPanSpeed = 20
  // Leave browser shortcuts such as Alt+Left alone; the controls would treat them as panning.
  window.addEventListener(
    "keydown",
    (event) => {
      if (event.altKey || event.metaKey) event.stopImmediatePropagation()
    },
    { capture: true },
  )
  controls.listenToKeyEvents(window)

  // Keep the point being looked at on the island, moving the camera by the same amount.
  const limit = GRID_SIZE / 2
  const before = new THREE.Vector3()
  controls.addEventListener("change", () => {
    before.copy(controls.target)
    controls.target.x = THREE.MathUtils.clamp(before.x, -limit, limit)
    controls.target.z = THREE.MathUtils.clamp(before.z, -limit, limit)
    camera.position.add(controls.target).sub(before)
  })
  return controls
}

/** Throws if the browser can't provide WebGL. */
export function createView(canvas: HTMLCanvasElement): View {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true })
  renderer.shadowMap.enabled = true

  const scene = new THREE.Scene()
  scene.background = new THREE.Color(SKY)
  scene.fog = new THREE.Fog(SKY, 90, 260)
  addLights(scene)

  const camera = new THREE.PerspectiveCamera(START_VIEW.fov, 1, START_VIEW.near, START_VIEW.far)
  camera.position.set(...START_VIEW.position)
  const controls = createControls(camera, canvas)

  new ResizeObserver(() => {
    const { clientWidth: width, clientHeight: height } = canvas
    if (width === 0 || height === 0) return
    renderer.setPixelRatio(Math.min(devicePixelRatio, MAX_PIXEL_RATIO))
    renderer.setSize(width, height, false)
    camera.aspect = width / height
    camera.updateProjectionMatrix()
    renderer.render(scene, camera) // resizing clears the canvas, which would flash
  }).observe(canvas)

  return {
    scene,
    camera,
    controls,
    renderer,
    start(update) {
      let last = performance.now()
      renderer.setAnimationLoop(() => {
        const now = performance.now()
        update((now - last) / 1000)
        last = now
        controls.update()
        renderer.render(scene, camera)
      })
    },
  }
}
