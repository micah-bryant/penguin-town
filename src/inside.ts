import * as THREE from "three"
import { expectBehindDoors } from "./foresight"
import { type Limb, loadModels, loadRoom, type Room } from "./render/assets"
import { CrowdLayer } from "./render/crowd"
import { addMoving } from "./render/moving"
import { addRoomParts, movePieces } from "./render/roomParts"
import { createView, LONGEST_STEP, ROOMLIGHT, START_VIEW, type View } from "./render/scene"
import { ROOM_SHADOWS } from "./render/shadows"
import type { Point3 } from "./sim/plan"
import { type GameName, GAMES, hasFrontDoor, type RoomEntry, type RoomName, ROOMS, roomTitle } from "./sim/rooms"
import { Visitors } from "./sim/visitors"
import { createRoomDialog } from "./ui/roomDialog"

export const MOST_PENGUINS = 40
const BUBBLE_HEIGHT = 0.62
/** Room for this many balls, sticks, cones and boxes each, more than are ever drawn at once in a room. */
const MOST_BITS = 400
/** More pets than live in any room and are bought there at once. */
export const MOST_PETS = 40
/** How far from its middle a doorway can be tapped, in the room's units. */
const DOORWAY_REACH = 0.7
/** How far the player can look around, which is as far as the largest room goes. */
const REACH = 6.5
/** How far away one can look at a room from. */
const FARTHEST = 50

interface Stage {
  view: View
  /** The penguins and everything they have with them, and the pets. */
  crowd: CrowdLayer
}

/** How a room is looked at: from how far off, how high the point is that is looked at, both as shares of half its width, and which
 * way that is. */
const LOOKS = {
  room: { far: 2.55, up: 0.14, high: 0.62, back: 0.79 },
  // In the open air it can be nearer, as nothing is lost at the edges but sky. There one looks a little less from above, as in the original.
  outdoors: { far: 2.24, up: 0.07, high: 0.57, back: 0.82 },
  high: { far: 2.78, up: 0.36, high: 0.57, back: 0.82 },
} as const

/**
 * Far enough back to see the whole room. The first distance suits wide screens, the second fits the room's width on
 * narrow ones. Both were chosen by eye.
 */
function lookAtRoom(
  { camera, controls }: View,
  room: THREE.Mesh,
  { clientWidth, clientHeight }: HTMLElement,
  { outdoors, side, isHigh }: RoomEntry,
) {
  room.geometry.computeBoundingBox()
  const { max } = room.geometry.boundingBox!
  const { side: halfWidth, front } = outdoors ?? { side: side ?? max.x, front: max.z }
  const halfHeight = Math.tan(THREE.MathUtils.degToRad(START_VIEW.fov / 2))
  const { far, up, high, back } = LOOKS[outdoors ? "outdoors" : isHigh ? "high" : "room"]
  const distance = Math.max(halfWidth * far, (halfWidth * clientHeight) / (halfHeight * clientWidth) + front * 0.6)
  controls.target.set(0, halfWidth * up, 0)
  // From much farther away one would see where the scenery around it ends.
  controls.maxDistance = outdoors ? Math.min(distance * 1.6, FARTHEST) : FARTHEST
  camera.position.set(0, high, back).multiplyScalar(distance).add(controls.target)
  controls.update()
}

const dispose = ({ model, pieces }: Room) => {
  for (const { geometry } of [model, ...Object.values(pieces)]) geometry.dispose()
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
 * Returns a function that opens one. Each room is downloaded when it is opened, unless it was the last one shown, was
 * expected (see foresight.ts) or is still in the browser's storage.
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
    const held = ["pizzaSlice", "mug", "guitar", "tuba", "maraca", "receiver"] as const
    const models = await loadModels(["pet", "petGrumpy", "petToothy", ...held])
    if (stage) return stage // made by an earlier visit that ended before this arrived
    const view = createView(dialog.canvas, {
      reach: REACH,
      shadows: ROOM_SHADOWS,
      light: ROOMLIGHT,
      distances: [4, FARTHEST],
      sideways: 50,
      keys: dialog.keys,
    })
    const crowd = new CrowdLayer(penguin, models, { penguins: MOST_PENGUINS, pets: MOST_PETS, bits: MOST_BITS })
    view.scene.add(crowd.group)
    return (stage = { view, crowd })
  }

  const point = new THREE.Vector3()
  /** Where a place in the room is on the page. The result is reused by the next call. */
  function onPage({ view: { camera } }: Stage, x: number, y: number, z: number) {
    const { width, height } = dialog.pageSize() // measured once, not after each door moves
    point.set(x, y, z).project(camera)
    if (point.z > 1) point.multiplyScalar(-1000) // behind the camera, where left and right swap: far off the page
    return point.set(((1 + point.x) / 2) * width, ((1 - point.y) / 2) * height, 0)
  }

  const head = { x: 0, y: 0, z: 0 }
  function drawBubble(on: Stage, visitors: Visitors) {
    const thought = visitors.thoughts.at(visitors.clock, visitors.all)
    if (!thought) return dialog.showBubble(undefined)
    visitors.locate(thought.walker, head)
    const { x, y } = onPage(on, head.x, head.y + BUBBLE_HEIGHT, head.z)
    dialog.showBubble(thought.text, x, y)
  }

  const sideways = new THREE.Vector3()
  function drawDoor(on: Stage, i: number, { x, y, z }: Point3) {
    sideways.setFromMatrixColumn(on.view.camera.matrixWorld, 0).multiplyScalar(DOORWAY_REACH)
    const edge = onPage(on, x + sideways.x, y + sideways.y, z + sideways.z).x
    const { x: left, y: top } = onPage(on, x, y, z)
    dialog.placeDoor(i, left, top, 2 * Math.abs(edge - left))
  }

  const sight = new THREE.Matrix4()
  /** What the doors were last placed for: how the camera saw the room, and the page. They only move when that changes. */
  const placedFor = { sight: new THREE.Matrix4(), page: undefined as object | undefined }
  function drawDoors(on: Stage, places: readonly Point3[]) {
    const { camera } = on.view
    const page = dialog.pageSize()
    sight.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)
    if (page === placedFor.page && sight.equals(placedFor.sight)) return
    placedFor.sight.copy(sight)
    placedFor.page = page
    for (const [i, place] of places.entries()) drawDoor(on, i, place)
  }

  function draw(on: Stage, name: RoomName, visitors: Visitors, { moving, pieces }: Room, seconds: number) {
    const { crowd } = on
    crowd.clear()
    crowd.draw(visitors, seconds)
    addRoomParts(crowd.bits, name, visitors.clock, visitors, crowd.prop("receiver"), crowd.heads)
    addMoving(crowd.bits, moving, visitors.clock)
    movePieces(name, pieces, visitors.clock, visitors)
    crowd.show()
    drawBubble(on, visitors)
  }

  /** Takes away the room and everybody in it. */
  function clearStage() {
    dialog.showBubble(undefined)
    if (!stage || !room) return
    stage.view.scene.remove(room)
    room = undefined
    stage.crowd.forget()
    stage.crowd.clear()
  }

  // A phone that is turned needs another distance.
  matchMedia("(orientation: portrait)").addEventListener("change", () => {
    if (stage && room) lookAtRoom(stage.view, room, dialog.canvas, ROOMS[kept!.name]!)
  })

  /** Goes to a room. The one on show stays until the next has arrived. */
  async function show(name: RoomName) {
    const thisVisit = ++visit
    dialog.showStatus("Opening the door…")
    const entry = ROOMS[name]!
    try {
      const loading = kept?.name === name ? kept.room : loadRoom(name)
      const [arrived, ready] = await Promise.all([loading, stage ?? setStage()])
      if (visit !== thisVisit) return
      onArrive(name)
      const { model, pieces, plan, doors: doorways, entrance, games } = arrived
      const { view } = ready
      clearStage()
      if (kept && kept.room !== arrived) dispose(kept.room)
      kept = { name, room: arrived }
      // The front door of a building leads outside. The way into any other room is one of its doors already.
      const isAtFrontDoor = hasFrontDoor(name)
      const ways = [
        ...(entry.doors ?? []).map(({ to, label }) => ({ label, go: () => void show(to), at: doorways[to]! })),
        ...(isAtFrontDoor ? [{ label: "Go outside", go: dialog.close, at: entrance }] : []),
        ...games.map(({ game, ...at }) => ({
          label: `Play ${GAMES[game]}`,
          go: () => onPlay(game),
          at,
          isInPanel: true,
        })),
      ]
      const places = ways.map(({ at }) => at)
      dialog.describe(roomTitle(name), ways)
      room = new THREE.Mesh(model.geometry, model.materials)
      room.castShadow = room.receiveShadow = true
      for (const piece of Object.values(pieces)) room.add(piece)
      view.scene.add(room)
      view.setDark(entry.isDark === true)
      const visitors = new Visitors(plan, entry)
      view.setSky(entry.outdoors?.sky)
      lookAtRoom(view, room, dialog.canvas, entry)
      dialog.showStatus("")
      view.start((seconds) => {
        const step = Math.min(seconds, LONGEST_STEP)
        if (!still) visitors.advance(step)
        draw(ready, name, visitors, arrived, still ? 0 : step)
        drawDoors(ready, places)
      })
      expectBehindDoors(name)
    } catch (error) {
      console.error(error)
      if (visit === thisVisit) {
        dialog.showStatus("The door is stuck. Check your connection and try again.")
        stage?.view.refresh() // the names of the doors make room for that
      }
    }
  }

  return (name: RoomName) => {
    onEnter()
    dialog.describe(roomTitle(name))
    dialog.open()
    void show(name)
  }
}
