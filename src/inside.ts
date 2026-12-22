import * as THREE from "three"
import { type Limb, loadModel, loadRoom, type Room } from "./render/assets"
import { PenguinLayer } from "./render/penguins"
import { maracasAt, rocking } from "./render/poses"
import { addPizza, addSnowball, createSnowballs, PropLayer, SLICES } from "./render/props"
import { createView, LONGEST_STEP, START_VIEW, type View } from "./render/scene"
import type { ThingType } from "./sim/catalog"
import {
  activityEntry,
  type GameName,
  GAMES,
  hasFrontDoor,
  type Item,
  type RoomName,
  ROOMS,
  roomTitle,
} from "./sim/rooms"
import { type Point, type Visitor, Visitors } from "./sim/visitors"
import { createRoomDialog } from "./ui/roomDialog"

const MOST_PENGUINS = 40
/** This share of a room's spots is taken by visitors. */
const CROWD = 0.85
const BUBBLE_SECONDS = 3
const BUBBLE_HEIGHT = 0.62
/** The middle of a table, seen from the seat beside it, in the sizes of the scripts in blender/rooms. */
const TO_TABLE = { ahead: 0.36, up: 0.17 }
/** Where a penguin has its food, tube or instrument, seen from the penguin. */
const IN_FLIPPER = { ahead: 0.19, up: 0.17 }
const UNDERNEATH = { ahead: 0, up: -0.02 }
const AT_BELLY = { ahead: 0.22, up: 0.18 }
/** How far apart the two penguins of a snowball fight stand. */
const THROW_DISTANCE = 2.6
/** How far from its middle a doorway can be tapped, in the room's units. */
const DOORWAY_REACH = 0.7
/** How far the player can look around, which is as far as the largest room goes. */
const REACH = 6.5
/** Rooms are small, so their shadows can be sharper than the island's. */
const ROOM_SHADOWS = { left: -9.75, right: 9.75, bottom: -9.75, top: 9.75, sharpness: 52.5 }

interface Stage {
  view: View
  penguins: PenguinLayer
  props: Record<Item | "snowball", PropLayer>
  /** The penguins and everything they hold. */
  layers: readonly (PenguinLayer | PropLayer)[]
}

const DRAW_ITEM: Record<Item, (layer: PropLayer, visitor: Visitor) => void> = {
  pizza(layer, visitor) {
    const { activity, busyFor, spot } = visitor
    if (!activity) return addPizza(layer, visitor, IN_FLIPPER, 0)
    const table = { ahead: TO_TABLE.ahead * spot!.scale, up: TO_TABLE.up * spot!.scale }
    addPizza(layer, visitor, table, busyFor / activityEntry(activity).seconds)
  },
  mug: (layer, visitor) => layer.add(visitor, IN_FLIPPER),
  tube(layer, visitor) {
    if (visitor.pose === "sit") layer.add(visitor, UNDERNEATH)
  },
  guitar(layer, visitor) {
    const { turn, tip } = rocking(playedFor(visitor))
    layer.add({ ...visitor, heading: visitor.heading + turn }, { ...AT_BELLY, tip: 0.35 + tip })
  },
  tuba: (layer, visitor) => layer.add(visitor, { ahead: 0, up: 0, turn: rocking(playedFor(visitor)).turn }),
  maracas(layer, visitor) {
    for (const each of maracasAt(playedFor(visitor))) layer.add(visitor, each)
  },
}

/** Seconds it has been playing. 0 while it carries its instrument to or from the stage, so that doesn't sway yet. */
const playedFor = ({ activity, busyFor }: Visitor) => (activity ? busyFor : 0)

/**
 * Far enough back to see the whole room. The first distance suits wide screens, the second fits the room's width on
 * narrow ones. Both were chosen by eye.
 */
function lookAtRoom({ camera, controls }: View, room: THREE.Mesh, { clientWidth, clientHeight }: HTMLElement) {
  room.geometry.computeBoundingBox()
  const { x: halfWidth, z: front } = room.geometry.boundingBox!.max
  const halfHeight = Math.tan(THREE.MathUtils.degToRad(START_VIEW.fov / 2))
  const distance = Math.max(halfWidth * 2.55, (halfWidth * clientHeight) / (halfHeight * clientWidth) + front * 0.6)
  controls.target.set(0, halfWidth * 0.14, 0)
  camera.position.set(0, 0.62, 0.79).multiplyScalar(distance).add(controls.target)
  controls.update()
}

interface Actions {
  onEnter(): void
  /** The player is now in this room, having come in or gone through a door. */
  onArrive(room: RoomName): void
  onLeave(): void
  /** The player sits down at a table for a game. */
  onPlay(game: GameName): void
}

/**
 * Lets the player look inside buildings, where penguins come and go.
 * Returns a function that opens one. Each room is downloaded when it is opened, unless it was the last one shown.
 */
export function createVisits(
  penguin: Limb[],
  { onEnter, onArrive, onLeave, onPlay }: Actions,
  /** More buttons for the room's panel. */
  extras: readonly HTMLElement[],
) {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches
  let stage: Stage | undefined
  /** Goes up each time a room is asked for or the player leaves, so a room that arrives too late is not shown. */
  let visit = 0
  let room: THREE.Mesh | undefined
  /**
   * The room on show, or the last one shown, kept so that going back in needs nothing fetched or read again. Only one,
   * so that rooms don't pile up.
   */
  let kept: { name: RoomName; room: Room } | undefined

  const dialog = createRoomDialog(() => {
    visit++
    stage?.view.stop()
    clearStage()
    onLeave()
  }, extras)

  /** The second drawing area, with everything that rooms share. Only made once somebody goes inside. */
  async function setStage(): Promise<Stage> {
    const names = ["pizzaSlice", "mug", "tube", "guitar", "tuba", "maraca"]
    const [pizza, mug, tube, guitar, tuba, maraca] = await Promise.all(names.map(loadModel))
    if (stage) return stage // made by an earlier visit that ended before this arrived
    const view = createView(dialog.canvas, {
      reach: REACH,
      shadows: ROOM_SHADOWS,
      distances: [4, 50],
      sideways: 50,
      keys: dialog.keys,
    })
    const penguins = new PenguinLayer(penguin, MOST_PENGUINS)
    const props = {
      pizza: new PropLayer(pizza!, MOST_PENGUINS * SLICES),
      mug: new PropLayer(mug!, MOST_PENGUINS),
      tube: new PropLayer(tube!, MOST_PENGUINS),
      guitar: new PropLayer(guitar!, MOST_PENGUINS),
      tuba: new PropLayer(tuba!, MOST_PENGUINS),
      maracas: new PropLayer(maraca!, MOST_PENGUINS * 2),
      snowball: createSnowballs(MOST_PENGUINS),
    }
    view.scene.add(penguins.group, ...Object.values(props).map(({ mesh }) => mesh))
    return (stage = { view, penguins, props, layers: [penguins, ...Object.values(props)] })
  }

  function drawProps({ props }: Stage, visitor: Visitor) {
    const { activity, busyFor, item } = visitor
    if (item) DRAW_ITEM[item](props[item], visitor)
    if (activity === "throw") addSnowball(props.snowball, visitor, busyFor, THROW_DISTANCE)
  }

  const point = new THREE.Vector3()
  /** Where a place in the room is on the page. The result is reused by the next call. */
  function onPage({ view: { camera } }: Stage, x: number, y: number, z: number) {
    const { width, height } = dialog.pageSize() // measured once, not after each door moves
    point.set(x, y, z).project(camera)
    if (point.z > 1) point.multiplyScalar(-1000) // behind the camera, where left and right swap: far off the page
    return point.set(((1 + point.x) / 2) * width, ((1 - point.y) / 2) * height, 0)
  }

  function drawBubble(on: Stage, i: number, visitor: Visitor, order: string | undefined) {
    const { activity, busyFor, x, y, z } = visitor
    const text = activity && (activity === "order" ? order : activityEntry(activity).bubble)
    if (!text || busyFor > BUBBLE_SECONDS) return dialog.showBubble(i, undefined)
    const place = onPage(on, x, y + BUBBLE_HEIGHT, z)
    dialog.showBubble(i, text, place.x, place.y)
  }

  const sideways = new THREE.Vector3()
  function drawDoor(on: Stage, i: number, { x, y, z }: Point) {
    sideways.setFromMatrixColumn(on.view.camera.matrixWorld, 0).multiplyScalar(DOORWAY_REACH)
    const edge = onPage(on, x + sideways.x, y + sideways.y, z + sideways.z).x
    const { x: left, y: top } = onPage(on, x, y, z)
    dialog.placeDoor(i, left, top, 2 * Math.abs(edge - left))
  }

  const sight = new THREE.Matrix4()
  /** What the doors were last placed for: how the camera saw the room, and the page. They only move when that changes. */
  const placedFor = { sight: new THREE.Matrix4(), page: undefined as object | undefined }
  function drawDoors(on: Stage, places: readonly Point[]) {
    const { camera } = on.view
    const page = dialog.pageSize()
    sight.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)
    if (page === placedFor.page && sight.equals(placedFor.sight)) return
    placedFor.sight.copy(sight)
    placedFor.page = page
    for (const [i, place] of places.entries()) drawDoor(on, i, place)
  }

  function draw(on: Stage, visitors: Visitors, order: string | undefined, seconds: number) {
    const { penguins, layers } = on
    for (const layer of layers) layer.clear()
    for (const [i, visitor] of visitors.all.entries()) {
      const { pose, walked, busyFor, activity } = visitor
      if (!visitor.isOutside) {
        penguins.place(i, visitor, pose, activity || pose !== "walk" ? busyFor : walked, seconds)
        drawProps(on, visitor)
      }
      drawBubble(on, i, visitor, order)
    }
    for (const layer of layers) layer.show()
  }

  /** Takes away the room and everybody in it. */
  function clearStage() {
    for (let i = 0; i < MOST_PENGUINS; i++) dialog.showBubble(i, undefined)
    if (!stage || !room) return
    stage.view.scene.remove(room)
    room = undefined
    stage.penguins.forget()
    for (const layer of stage.layers) layer.clear()
  }

  // A phone that is turned needs another distance.
  matchMedia("(orientation: portrait)").addEventListener("change", () => {
    if (stage && room) lookAtRoom(stage.view, room, dialog.canvas)
  })

  /** Goes to a room. The one on show stays until the next has arrived. */
  async function show(name: RoomName) {
    const thisVisit = ++visit
    dialog.showStatus("Opening the door…")
    const { visits, order, doors = [] } = ROOMS[name]!
    try {
      const loading = kept?.name === name ? kept.room : loadRoom(name)
      const [arrived, ready] = await Promise.all([loading, stage ?? setStage()])
      if (visit !== thisVisit) return
      onArrive(name)
      const { model, plan, doors: doorways, entrance, games } = arrived
      const { view } = ready
      clearStage()
      if (kept && kept.room !== arrived) kept.room.model.geometry.dispose()
      kept = { name, room: arrived }
      // The front door of a building leads outside. The way into any other room is one of its doors already.
      const isAtFrontDoor = hasFrontDoor(name)
      const ways = [
        ...doors.map(({ to, label }) => ({ label, go: () => void show(to) })),
        ...(isAtFrontDoor ? [{ label: "Go outside", go: dialog.close }] : []),
        ...games.map(({ game }) => ({ label: `Play ${GAMES[game]}`, go: () => onPlay(game), isInPanel: true })),
      ]
      const places = [...doorways, ...(isAtFrontDoor ? [entrance] : []), ...games]
      dialog.describe(roomTitle(name), ways)
      room = new THREE.Mesh(model.geometry, model.materials)
      room.castShadow = room.receiveShadow = true
      view.scene.add(room)
      const visitors = new Visitors(plan, visits, Math.ceil(plan.spots.length * CROWD))
      lookAtRoom(view, room, dialog.canvas)
      dialog.showStatus("")
      view.start((seconds) => {
        const step = Math.min(seconds, LONGEST_STEP)
        if (!still) visitors.advance(step)
        draw(ready, visitors, order, step)
        drawDoors(ready, places)
      })
    } catch (error) {
      console.error(error)
      if (visit === thisVisit) {
        dialog.showStatus("The door is stuck. Check your connection and try again.")
        stage?.view.refresh() // the names of the doors make room for that
      }
    }
  }

  return (type: ThingType) => {
    onEnter()
    dialog.describe(roomTitle(type))
    dialog.open()
    void show(type)
  }
}
