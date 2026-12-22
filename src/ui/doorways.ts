import { type RoomName, roomTitle } from "../sim/rooms"

/** A press that travels further than this many pixels moves the view, and isn't a tap. */
const SLOP = { mouse: 5, touch: 12 }

const isNear = (from: PointerEvent, to: PointerEvent) =>
  Math.hypot(to.clientX - from.clientX, to.clientY - from.clientY) <=
  SLOP[to.pointerType === "mouse" ? "mouse" : "touch"]

/**
 * Lets the player go into a building by tapping or clicking it, and shows with the mouse pointer what can be entered.
 * `roomAt` finds the room that is entered at a point on the page.
 */
export function createDoorways(
  canvas: HTMLCanvasElement,
  roomAt: (clientX: number, clientY: number) => RoomName | undefined,
  onEnter: (room: RoomName) => void,
) {
  /** Where the press in progress began, unless it has moved the view. */
  let press: PointerEvent | undefined
  let hovered: PointerEvent | undefined

  canvas.addEventListener("pointerdown", (event) => {
    press = event.isPrimary && event.button === 0 ? event : undefined // a second finger turns the view
  })
  canvas.addEventListener("pointercancel", () => (press = undefined))
  canvas.addEventListener("pointerup", (event) => {
    const room = press && isNear(press, event) ? roomAt(event.clientX, event.clientY) : undefined
    press = undefined
    if (room) onEnter(room)
  })

  /** Looks once a frame at most, however often the mouse reports. */
  const showHovered = () => {
    const room = hovered && roomAt(hovered.clientX, hovered.clientY)
    hovered = undefined
    canvas.style.cursor = room ? "pointer" : ""
    canvas.title = room ? roomTitle(room) : ""
  }
  canvas.addEventListener("pointermove", (event) => {
    if (press && !isNear(press, event)) press = undefined // for good, even if it comes back
    if (event.pointerType !== "mouse" || event.buttons !== 0) return
    if (!hovered) requestAnimationFrame(showHovered)
    hovered = event
  })
}
