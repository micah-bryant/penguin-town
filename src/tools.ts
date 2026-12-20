import type { MapControls } from "three/addons/controls/MapControls.js"
import type { ObjectLayer } from "./render/objects"
import { type GroundPicker, type PlacementGuide, snapToGrid } from "./render/placement"
import { catalogEntry, type ObjectType } from "./sim/catalog"
import { fitsOnIsland, type Rotation, type Spot, turn } from "./sim/grid"
import type { Island, PlacedObject } from "./sim/state"

/** A press that travels further than this many pixels is a camera drag, not a click. */
const CLICK_SLOP = 5

type Mode =
  | { kind: "select"; id?: number }
  | { kind: "build"; type: ObjectType }
  | { kind: "move"; id: number; type: ObjectType }

interface Parts {
  canvas: HTMLCanvasElement
  controls: MapControls
  picker: GroundPicker
  guide: PlacementGuide
  layer: ObjectLayer
  island: Island
  /** Called whenever the selected object or the building being placed changes. */
  onModeChange(selected: PlacedObject | undefined, building: ObjectType | undefined): void
}

/** Turns pointer and key presses into building, selecting and moving. */
export class Tools {
  readonly #parts: Parts
  #mode: Mode = { kind: "select" }
  #rotation: Rotation = 0
  #pointer: { x: number; y: number } | undefined
  #press: { x: number; y: number } | undefined
  #lastPainted: Spot | undefined

  constructor(parts: Parts) {
    this.#parts = parts
    const { canvas, controls, island } = parts
    // Capture phase, so painting can switch the camera off before it sees the press.
    canvas.addEventListener("pointerdown", (event) => this.#down(event), { capture: true })
    canvas.addEventListener("pointermove", (event) => this.#move(event))
    canvas.addEventListener("pointerup", (event) => this.#up(event))
    canvas.addEventListener("pointercancel", () => this.#endPress())
    canvas.addEventListener("pointerleave", () => {
      this.#pointer = undefined
      this.#refresh()
    })
    window.addEventListener("keydown", (event) => this.#key(event))
    controls.addEventListener("change", () => this.#refresh())
    island.onChange(() => this.#islandChanged())
  }

  /** Starts placing this type, or stops if it was already chosen. */
  build(type: ObjectType) {
    const same = this.#mode.kind === "build" && this.#mode.type === type
    this.#rotation = 0
    this.#enter(same ? { kind: "select" } : { kind: "build", type })
  }

  startMoving(id: number) {
    const object = this.#parts.island.get(id)
    if (!object) return
    this.#rotation = object.rotation
    this.#enter({ kind: "move", id, type: object.type })
  }

  deselect() {
    this.#enter({ kind: "select" })
  }

  #enter(mode: Mode) {
    this.#mode = mode
    this.#endPress()
    const { layer, guide, island } = this.#parts
    const movingId = mode.kind === "move" ? mode.id : undefined
    if (layer.hiddenId !== movingId) {
      layer.hiddenId = movingId
      layer.update(island)
    }
    guide.showGrid(mode.kind !== "select")
    this.#announce()
    this.#refresh()
  }

  #announce() {
    const mode = this.#mode
    const selected = mode.kind === "select" && mode.id !== undefined ? this.#parts.island.get(mode.id) : undefined
    this.#parts.guide.select(selected)
    this.#parts.onModeChange(selected, mode.kind === "build" ? mode.type : undefined)
  }

  #islandChanged() {
    const mode = this.#mode
    if (mode.kind !== "build" && mode.id !== undefined && !this.#parts.island.get(mode.id)) this.deselect()
    else this.#announce()
  }

  /** Where the thing in hand would go right now. */
  #target(): { spot: Spot; allowed: boolean } | undefined {
    const mode = this.#mode
    if (mode.kind === "select" || !this.#pointer) return undefined
    const point = this.#parts.picker.pick(this.#pointer.x, this.#pointer.y)
    if (!point) return undefined
    const spot = snapToGrid(mode.type, this.#rotation, point)
    const allowed = this.#parts.island.canPlace(mode.type, spot, mode.kind === "move" ? mode.id : undefined)
    return { spot, allowed }
  }

  #refresh() {
    const target = this.#target()
    const mode = this.#mode
    if (target && mode.kind !== "select") this.#parts.guide.showGhost(mode.type, target.spot, target.allowed)
    else this.#parts.guide.hideGhost()
  }

  #down(event: PointerEvent) {
    this.#pointer = { x: event.clientX, y: event.clientY }
    this.#press = this.#pointer
    if (event.button !== 0 || this.#mode.kind !== "build" || !catalogEntry(this.#mode.type).paintable) return
    this.#parts.controls.enabled = false
    this.#parts.canvas.setPointerCapture(event.pointerId)
    this.#paint()
  }

  #move(event: PointerEvent) {
    this.#pointer = { x: event.clientX, y: event.clientY }
    if (this.#lastPainted) this.#paint()
    this.#refresh()
  }

  #up(event: PointerEvent) {
    const press = this.#press
    const painted = this.#lastPainted !== undefined
    this.#endPress()
    if (painted || !press) return
    if (Math.hypot(event.clientX - press.x, event.clientY - press.y) > CLICK_SLOP) return
    if (event.button === 0) this.#click(event)
    else if (event.button === 2 && this.#mode.kind !== "select") this.deselect()
  }

  #click(event: PointerEvent) {
    const { island, picker } = this.#parts
    const mode = this.#mode
    if (mode.kind === "select") {
      const point = picker.pick(event.clientX, event.clientY)
      const spot: Spot = { x: Math.floor(point?.x ?? -1), z: Math.floor(point?.z ?? -1), rotation: 0 }
      const object = fitsOnIsland(spot, { width: 1, depth: 1 }) ? island.objectAt(spot.x, spot.z) : undefined
      this.#enter({ kind: "select", id: object?.id })
      return
    }
    const target = this.#target()
    if (!target?.allowed) return
    if (mode.kind === "build") island.place(mode.type, target.spot)
    else if (island.move(mode.id, target.spot)) this.#enter({ kind: "select", id: mode.id })
    this.#refresh()
  }

  /** Lays tiles in an unbroken line from the last painted one, however fast the pointer moves. */
  #paint() {
    const target = this.#target()
    if (!target || this.#mode.kind !== "build") return
    const from = this.#lastPainted ?? target.spot
    const steps = Math.max(1, Math.abs(target.spot.x - from.x), Math.abs(target.spot.z - from.z))
    for (let step = 0; step <= steps; step++) {
      this.#parts.island.place(this.#mode.type, {
        x: Math.round(from.x + ((target.spot.x - from.x) * step) / steps),
        z: Math.round(from.z + ((target.spot.z - from.z) * step) / steps),
        rotation: 0,
      })
    }
    this.#lastPainted = target.spot
  }

  #endPress() {
    this.#press = this.#lastPainted = undefined
    this.#parts.controls.enabled = true
  }

  #key(event: KeyboardEvent) {
    if (event.repeat || event.ctrlKey || event.metaKey || event.altKey) return
    if (event.key === "Escape") this.deselect()
    else if (event.key.toLowerCase() === "r") {
      this.#rotation = turn(this.#rotation)
      this.#refresh()
    }
  }
}
