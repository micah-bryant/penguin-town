import * as THREE from "three"

/** The time as the Snow Forts' clock shows it: 12-hour, with no leading zero and no AM or PM, like "4:57". */
export function clockText(time: Date): string {
  return `${time.getHours() % 12 || 12}:${String(time.getMinutes()).padStart(2, "0")}`
}

/** The model's color for the lettering, which shows on screen as written, like the models' colors. */
const COLOR = "#e8fbff"
/** The lettering's picture, in dots, and how many dots make a tile. The screen is 0.54 by 0.36 tiles. */
const [PICTURE_WIDTH, PICTURE_HEIGHT, DOTS_PER_TILE] = [256, 160, 512]
/** In tiles: the height of the digits, as the model had it, and the most the time may take across the screen. */
const [CAPITAL, WIDEST] = [0.19, 0.46]
/** Just in front of the screen, so that the two don't flicker into each other. */
const LIFT = 0.003
const MINUTE = 60_000

/** The time on the screens of one kind of model, drawn together and changed once a minute. */
export class ClockScreens {
  readonly #geometry: THREE.BufferGeometry
  readonly #context: CanvasRenderingContext2D
  readonly #texture: THREE.CanvasTexture
  readonly #material: THREE.MeshBasicMaterial
  #shownMinute = -1

  /** `screen` is where the model marks the middle of its screen, which faces along its Z. */
  constructor(screen: THREE.Matrix4) {
    this.#geometry = new THREE.PlaneGeometry(PICTURE_WIDTH / DOTS_PER_TILE, PICTURE_HEIGHT / DOTS_PER_TILE)
      .translate(0, 0, LIFT)
      .applyMatrix4(screen)
    const canvas = Object.assign(document.createElement("canvas"), { width: PICTURE_WIDTH, height: PICTURE_HEIGHT })
    this.#context = canvas.getContext("2d")!
    this.#texture = new THREE.CanvasTexture(canvas)
    this.#texture.colorSpace = THREE.SRGBColorSpace
    this.#material = new THREE.MeshBasicMaterial({ map: this.#texture, transparent: true, depthWrite: false })
  }

  /** Room for `count` screens, each placed by the same matrix as the model it belongs to. */
  mesh(count: number): THREE.InstancedMesh {
    const mesh = new THREE.InstancedMesh(this.#geometry, this.#material, count)
    mesh.onBeforeRender = () => this.#show(Date.now())
    return mesh
  }

  #show(now: number) {
    const minute = Math.floor(now / MINUTE) // time zones are whole minutes apart, so this changes with the local minute
    if (minute === this.#shownMinute) return
    this.#shownMinute = minute
    const context = this.#context
    const size = (CAPITAL * DOTS_PER_TILE) / 0.73 // a capital is about 0.73 of the font size
    context.clearRect(0, 0, PICTURE_WIDTH, PICTURE_HEIGHT)
    context.font = `bold ${size}px sans-serif`
    context.fillStyle = COLOR
    context.textAlign = "center"
    const text = clockText(new Date(now))
    const { actualBoundingBoxAscent: above, actualBoundingBoxDescent: below } = context.measureText(text)
    // Centered by the digits themselves, and narrowed to fit as the model's lettering was.
    context.fillText(text, PICTURE_WIDTH / 2, (PICTURE_HEIGHT + above - below) / 2, WIDEST * DOTS_PER_TILE)
    this.#texture.needsUpdate = true
  }
}
