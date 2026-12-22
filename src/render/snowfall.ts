import * as THREE from "three"

const FLAKES = 1500
/** Flakes fill a box this wide and high over the island. */
const WIDTH = 100
const HEIGHT = 26
const FALL_SPEED = 1.8

/**
 * A soft round dot, so there is no image to download. It isn't drawn on a canvas, because browsers on iPhones speckle
 * what comes from those, so that sites can't tell one phone from another by it.
 */
export function flakeTexture(): THREE.DataTexture {
  const size = 32
  const dots = new Uint8Array(size * size * 4).fill(255)
  for (let i = 0; i < size * size; i++) {
    const fromMiddle = Math.hypot((i % size) + 0.5 - size / 2, Math.floor(i / size) + 0.5 - size / 2)
    dots[i * 4 + 3] = 255 * THREE.MathUtils.clamp((size / 2 - fromMiddle) / 14, 0, 1)
  }
  const texture = new THREE.DataTexture(dots, size, size)
  texture.magFilter = texture.minFilter = THREE.LinearFilter
  texture.needsUpdate = true
  return texture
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
