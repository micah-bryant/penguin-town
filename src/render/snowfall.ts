import * as THREE from "three"

const FLAKES = 1500
/** Flakes fill a box this wide and high over the island. */
const WIDTH = 100
const HEIGHT = 26
const FALL_SPEED = 1.8

/** A soft round dot, drawn here so there is no image to download. */
function flakeTexture(): THREE.Texture {
  const canvas = document.createElement("canvas")
  canvas.width = canvas.height = 32
  const context = canvas.getContext("2d")!
  const glow = context.createRadialGradient(16, 16, 2, 16, 16, 16)
  glow.addColorStop(0, "rgba(255,255,255,1)")
  glow.addColorStop(1, "rgba(255,255,255,0)")
  context.fillStyle = glow
  context.fillRect(0, 0, 32, 32)
  return new THREE.CanvasTexture(canvas)
}

/** Light snow. Returns what to add to the scene and a function that moves it along. */
export function createSnowfall(): { snow: THREE.Points; fall(seconds: number): void } {
  const { euclideanModulo, randFloatSpread } = THREE.MathUtils
  const places = new Float32Array(FLAKES * 3)
  for (let i = 0; i < places.length; i += 3) {
    places[i] = randFloatSpread(WIDTH)
    places[i + 1] = Math.random() * HEIGHT
    places[i + 2] = randFloatSpread(WIDTH)
  }
  const position = new THREE.BufferAttribute(places, 3)
  const material = new THREE.PointsMaterial({ map: flakeTexture(), size: 0.3, transparent: true, depthWrite: false })
  const snow = new THREE.Points(new THREE.BufferGeometry().setAttribute("position", position), material)

  let time = 0
  return {
    snow,
    fall(seconds) {
      time += seconds
      for (let i = 0; i < places.length; i += 3) {
        places[i]! += Math.sin(time * 0.7 + i) * 0.25 * seconds
        places[i + 1] = euclideanModulo(places[i + 1]! - FALL_SPEED * (0.7 + (i % 7) * 0.1) * seconds, HEIGHT)
      }
      position.needsUpdate = true
    },
  }
}
