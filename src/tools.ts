import { MOUSE, TOUCH } from "three"
import type { MapControls } from "three/addons/controls/MapControls.js"
import type { ObjectLayer } from "./render/objects"
import { type Picker, type PlacementGuide, snapToGrid } from "./render/placement"
import { catalogEntry, type ObjectType } from "./sim/catalog"
import { footprint, GRID_SIZE, isLand, type Rotation, type Spot, tilesBetween, turn, type Point } from "./sim/grid"
import type { Island, PlacedObject } from "./sim/state"

/** A press that travels further than this many pixels is a drag, not a click. */
const CLICK_SLOP = { mouse: 5, touch: 12 }
/**
 * How far off the map, in tiles, pointing still shows a preview.
 * Painting allows none, or a path dragged over the sea would follow the edge.
 */
const EDGE_MARGIN = 1.5

type Mode =
  { kind: "select"; id?: number } | { kind: "build"; type: ObjectType } | { kind: "move"; id: number; type: ObjectType }

export interface ToolStatus {
  selected?: PlacedObject
  /** What is about to be placed. */
  holding?: {
    type: ObjectType
    moving: boolean
    /** Fingers have no hover, so they choose a spot first and then confirm it. */
    touch: boolean
    canPlace: boolean
    affordable: boolean
  }
}

interface Parts {
  canvas: HTMLCanvasElement
  controls: MapControls
  picker: Picker
  guide: PlacementGuide
  layer: ObjectLayer
  island: Island
  onStatus(status: ToolStatus): void
}

/** Turns pointer and key presses into building, selecting and moving. */
export class Tools {
  readonly #parts: Parts
  #mode: Mode = { kind: "select" }
  #rotation: Rotation = 0
  /** Whether the player last used a finger rather than a mouse. */
  #touch = false
  /** Where the thing in hand is aimed. */
  #aim: Point | undefined
  /** Last mouse position over the island, to keep aiming while the camera moves. */
  #hover: PointerEvent | undefined
  readonly #pointersDown = new Set<number>()
  /** The press in progress, unless it has become a camera gesture. */
  #press: { start: PointerEvent; painting: boolean } | undefined
  #lastPainted: Spot | undefined

  constructor(parts: Parts) {
    this.#parts = parts
    const { canvas, controls, island } = parts
    window.addEventListener("pointerdown", (event) => (this.#touch = event.pointerType !== "mouse"), { capture: true })
    canvas.addEventListener("pointerdown", (event) => this.#down(event))
    canvas.addEventListener("pointermove", (event) => this.#move(event))
    canvas.addEventListener("pointerup", (event) => this.#up(event))
    canvas.addEventListener("pointercancel", (event) => this.#cancelPress(event))
    canvas.addEventListener("pointerleave", (event) => this.#leave(event))
    window.addEventListener("keydown", (event) => this.#key(event))
    controls.addEventListener("change", () => this.#cameraMoved())
    island.onChange(() => this.#islandChanged())
  }

  /** Starts placing this type, or stops if it was already chosen. */
  build(type: ObjectType) {
    const same = this.#mode.kind === "build" && this.#mode.type === type
    this.#rotation = 0
    const { x, z } = this.#parts.controls.target
    this.#aim = this.#touch ? { x: x + GRID_SIZE / 2, z: z + GRID_SIZE / 2 } : undefined
    this.#enter(same ? { kind: "select" } : { kind: "build", type })
  }

  startMoving(id: number) {
    const object = this.#parts.island.get(id)
    if (!object) return
    this.#rotation = object.rotation
    const { width, depth } = footprint(object.type, object.rotation)
    this.#aim = { x: object.x + width / 2, z: object.z + depth / 2 }
    this.#enter({ kind: "move", id, type: object.type })
  }

  rotate() {
    this.#rotation = turn(this.#rotation)
    this.refresh()
  }

  /** Puts down what is in hand, if it fits where it is aimed. */
  confirm() {
    const { island } = this.#parts
    const mode = this.#mode
    const target = this.#target()
    if (!target?.allowed) return
    if (mode.kind === "build") {
      if (this.#touch) this.#aim = undefined // the spot is used up; wait for the next tap
      island.place(mode.type, target.spot)
    } else if (mode.kind === "move" && island.move(mode.id, target.spot)) {
      this.#enter({ kind: "select", id: mode.id })
    }
    this.refresh()
  }

  deselect() {
    this.#enter({ kind: "select" })
  }

  #enter(mode: Mode) {
    this.#mode = mode
    this.#press = this.#lastPainted = undefined
    const { controls, layer, guide, island } = this.#parts
    const movingId = mode.kind === "move" ? mode.id : undefined
    if (layer.hiddenId !== movingId) {
      layer.hiddenId = movingId
      layer.update(island)
    }
    guide.showGrid(mode.kind !== "select")

    // While painting, one finger or the left button draws, and two fingers move the camera.
    const painting = this.#painting()
    controls.mouseButtons.LEFT = painting ? null : MOUSE.PAN
    controls.touches.ONE = painting ? null : TOUCH.PAN
    controls.touches.TWO = painting ? TOUCH.DOLLY_PAN : TOUCH.DOLLY_ROTATE
    this.refresh()
  }

  #painting(): boolean {
    return this.#mode.kind === "build" && catalogEntry(this.#mode.type).paintable === true
  }

  #islandChanged() {
    const mode = this.#mode
    const { island } = this.#parts
    const gone = mode.kind !== "build" && mode.id !== undefined && !island.get(mode.id)
    const finished = mode.kind === "build" && island.isTaken(mode.type) // there can't be another
    if (gone || finished) this.deselect()
    else this.refresh()
  }

  /** Where the thing in hand would go right now. */
  #target(): { spot: Spot; allowed: boolean } | undefined {
    const mode = this.#mode
    if (mode.kind === "select" || !this.#aim || !this.#aimedAtIsland(this.#aim)) return undefined
    const spot = snapToGrid(mode.type, this.#rotation, this.#aim)
    const fits = this.#parts.island.canPlace(mode.type, spot, mode.kind === "move" ? mode.id : undefined)
    return { spot, allowed: fits && this.#affordable() }
  }

  /** Moving is free; building has to be paid for. */
  #affordable(): boolean {
    const mode = this.#mode
    return mode.kind !== "build" || this.#parts.island.canBuy(mode.type)
  }

  #aimedAtIsland({ x, z }: Point): boolean {
    const margin = this.#painting() ? 0 : EDGE_MARGIN
    return Math.min(x, z) >= -margin && Math.max(x, z) < GRID_SIZE + margin
  }

  /** Brings the preview, the selection marker and the panels up to date. */
  refresh() {
    const { guide, island, onStatus } = this.#parts
    const mode = this.#mode
    if (mode.kind === "select") {
      const selected = mode.id === undefined ? undefined : island.get(mode.id)
      guide.hideGhost()
      guide.select(selected)
      onStatus({ selected })
      return
    }
    const target = this.#target()
    if (target && !(this.#touch && this.#painting())) guide.showGhost(mode.type, target.spot, target.allowed)
    else guide.hideGhost()
    guide.select(undefined)
    onStatus({
      holding: {
        type: mode.type,
        moving: mode.kind === "move",
        touch: this.#touch,
        canPlace: target?.allowed ?? false,
        affordable: this.#affordable(),
      },
    })
  }

  #aimAt(event: PointerEvent) {
    this.#aim = this.#parts.picker.ground(event.clientX, event.clientY)
  }

  #cameraMoved() {
    if (!this.#hover || this.#mode.kind === "select") return
    this.#aimAt(this.#hover)
    this.refresh()
  }

  #down(event: PointerEvent) {
    this.#pointersDown.add(event.pointerId)
    if (this.#pointersDown.size > 1) {
      this.#press = this.#lastPainted = undefined // a two-finger camera gesture
      return
    }
    this.#press = { start: event, painting: false }
    // A finger might be the first of two, so it only starts painting once it moves or lifts.
    if (event.pointerType === "mouse") this.#startPainting()
  }

  #move(event: PointerEvent) {
    const mouse = event.pointerType === "mouse"
    this.#hover = mouse ? event : undefined
    if (this.#press && !this.#press.painting && this.#isDrag(this.#press.start, event)) {
      this.#startPainting()
      // Otherwise it is the camera moving, and stays so even if the pointer comes back.
      if (!this.#press?.painting) this.#press = undefined
    }
    if (this.#press?.painting) this.#paint(event)
    if (mouse && this.#mode.kind !== "select") {
      this.#aimAt(event)
      this.refresh()
    }
  }

  #up(event: PointerEvent) {
    const press = this.#press
    this.#cancelPress(event)
    if (!press || press.painting || this.#isDrag(press.start, event)) return
    if (event.button === 0) this.#click(event)
    else if (event.button === 2 && this.#mode.kind !== "select") this.deselect()
  }

  #cancelPress(event: PointerEvent) {
    this.#pointersDown.delete(event.pointerId)
    this.#press = this.#lastPainted = undefined
  }

  #leave(event: PointerEvent) {
    if (event.pointerType !== "mouse") return
    this.#hover = undefined
    if (this.#mode.kind === "select") return
    this.#aim = undefined
    this.refresh()
  }

  #isDrag(from: PointerEvent, to: PointerEvent): boolean {
    const slop = to.pointerType === "mouse" ? CLICK_SLOP.mouse : CLICK_SLOP.touch
    return Math.hypot(to.clientX - from.clientX, to.clientY - from.clientY) > slop
  }

  #click(event: PointerEvent) {
    if (this.#mode.kind === "select") this.#selectAt(event)
    else if (this.#painting()) this.#paint(event)
    else {
      this.#aimAt(event)
      if (this.#touch) this.refresh()
      else this.confirm()
    }
    this.#lastPainted = undefined
  }

  #selectAt(event: PointerEvent) {
    const { island, layer, picker } = this.#parts
    const hitId = layer.hit(picker.ray(event.clientX, event.clientY))
    if (hitId !== undefined) {
      this.#enter({ kind: "select", id: hitId })
      return
    }
    // The click missed every model, but may still be on a tile that one covers.
    const point = picker.ground(event.clientX, event.clientY)
    const tile: Spot = { x: Math.floor(point?.x ?? -1), z: Math.floor(point?.z ?? -1), rotation: 0 }
    const object = isLand(tile.x, tile.z) ? island.objectAt(tile.x, tile.z) : undefined
    this.#enter({ kind: "select", id: object?.id })
  }

  #startPainting() {
    if (!this.#press || this.#press.start.button !== 0 || !this.#painting()) return
    this.#press.painting = true
    this.#paint(this.#press.start)
  }

  /** Lays tiles in an unbroken line from the last painted one, however fast the pointer moves. */
  #paint(event: PointerEvent) {
    this.#aimAt(event)
    const target = this.#target()
    if (!target || this.#mode.kind !== "build") {
      this.#lastPainted = undefined // off the map; start a new line on return
      return
    }
    for (const tile of tilesBetween(this.#lastPainted ?? target.spot, target.spot)) {
      if (!this.#affordable()) {
        this.#press = undefined // end the stroke, or it would go on with gaps as coins trickle in
        return
      }
      this.#parts.island.place(this.#mode.type, { ...tile, rotation: 0 })
    }
    this.#lastPainted = target.spot
  }

  #key(event: KeyboardEvent) {
    if (event.repeat || event.ctrlKey || event.metaKey || event.altKey) return
    if (event.key === "Escape") this.deselect()
    else if (event.key.toLowerCase() === "r" && this.#mode.kind !== "select") this.rotate()
  }
}
