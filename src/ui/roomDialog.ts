import { createButton } from "./button"
import { createDialog } from "./dialog"

/** Pixels between a door's button and the edge of the page, the panel or another door, at least. */
const DOOR_MARGIN = 6
/**
 * The smallest and largest a doorway may be on the page: large enough for a finger, and small enough to leave room
 * for dragging the room around, which the doorway doesn't pass on.
 */
const DOORWAY_SIZES = { smallest: 48, largest: 120 }
/** Pixels a door's name may need on each side of its doorway, and above it. */
const NAME_ROOM = { side: 120, above: 50 }

const clamp = (value: number, low: number, high: number) => Math.max(low, Math.min(high, value))

/** Something in a room that the player can tap: a door, stairs, a table or an arcade machine. */
export interface Way {
  /** What it does, which shows when it is pointed at. */
  label: string
  go(): void
  /**
   * Also a button in the panel, as games are: screen readers and keys use that one and skip this, which hides when it
   * can't be on the thing itself.
   */
  isInPanel?: boolean
}

/**
 * The full-screen page for the inside of a building. It calls `onClose` however it is closed. `extras` are more
 * buttons for its panel.
 */
export function createRoomDialog(onClose: () => void, extras: readonly HTMLElement[]) {
  const { dialog, title } = createDialog("room", "room-title")
  dialog.addEventListener("close", onClose)

  const canvas = document.createElement("canvas")
  canvas.setAttribute("role", "img")
  const panel = document.createElement("div")
  panel.className = "panel"
  const status = document.createElement("p")
  status.setAttribute("role", "status")
  const close = () => dialog.close()
  const back = createButton("Back to the island", close)
  panel.append(back, ...extras, title, status)
  dialog.append(canvas, panel)

  let doors: HTMLButtonElement[] = []
  /** The panel's buttons that play each game in the room. */
  let plays: HTMLButtonElement[] = []
  /**
   * The size of the page and where the panel ends on it, and the size of each door's button: measured when first needed
   * and again only after a change, because measuring right after moving things makes the browser lay out the page.
   */
  let page: { width: number; height: number; panelRight: number; panelBottom: number } | undefined
  const nameSizes = new Map<HTMLButtonElement, { halfWidth: number; halfHeight: number }>()
  const measurePage = () =>
    (page ??= {
      width: canvas.clientWidth,
      height: canvas.clientHeight,
      panelRight: panel.offsetLeft + panel.offsetWidth,
      panelBottom: panel.offsetTop + panel.offsetHeight,
    })
  const forget = () => (page = undefined)
  addEventListener("resize", forget)
  new ResizeObserver(forget).observe(panel)
  /** Where each door's button is, for the next ones to stay clear of. */
  const placed: { x: number; y: number; halfWidth: number; halfHeight: number }[] = []
  const bubbles: HTMLElement[] = []
  /**
   * Where a door's button goes when it can't be on its doorway: around a point of the page, or at the nearest edge if
   * that is out of view. It never goes behind the panel, and moves below or above the doors before it if they are in
   * the way.
   */
  function placeName(i: number, x: number, y: number) {
    const door = doors[i]!
    const { width, height, panelRight, panelBottom } = measurePage()
    let size = nameSizes.get(door)
    if (!size) {
      size = { halfWidth: door.offsetWidth / 2 + DOOR_MARGIN, halfHeight: door.offsetHeight / 2 + DOOR_MARGIN }
      nameSizes.set(door, size)
    }
    const { halfWidth, halfHeight } = size
    const left = clamp(x, halfWidth, width - halfWidth)
    const besidePanel = left - halfWidth > panelRight
    const highest = halfHeight + (besidePanel ? 0 : panelBottom)
    let top = clamp(y, highest, height - halfHeight)
    for (const other of placed.slice(0, i))
      if (
        Math.abs(left - other.x) < halfWidth + other.halfWidth &&
        Math.abs(top - other.y) < halfHeight + other.halfHeight
      )
        top = other.y + (halfHeight + other.halfHeight) * (other.y + 3 * halfHeight > height ? -1 : 1)
    return { x: left, y: top, halfWidth, halfHeight }
  }

  return {
    canvas,
    keys: dialog,
    close,
    open() {
      forget() // it measures nothing while closed
      dialog.showModal()
    },
    /**
     * The size of the page the room is drawn on. It stays the same object until the page or the panel changes size, so
     * callers can compare it to tell.
     */
    pageSize: () => measurePage(),
    /** Names the room, and puts its ways on the page and its games in the panel. `placeDoor` then places each way. */
    describe(name: string, ways: readonly Way[] = []) {
      const cameThroughDoor = [...doors, ...plays].some((button) => button === document.activeElement)
      for (const play of plays) play.remove()
      const games = new Map(ways.filter(({ isInPanel }) => isInPanel).map(({ label, go }) => [label, go]))
      plays = Array.from(games, ([label, go]) => {
        const play = createButton(label, go)
        play.className = "primary"
        return play
      })
      status.before(...plays)
      for (const door of doors) door.remove()
      nameSizes.clear()
      forget()
      doors = ways.map(({ label, go, isInPanel }) => {
        const door = createButton("", go)
        door.className = "door"
        door.classList.toggle("in-panel", isInPanel === true)
        if (isInPanel) {
          door.tabIndex = -1
          door.setAttribute("aria-hidden", "true")
        }
        const words = document.createElement("span") // shown only when pointed at, or reached with the keyboard
        words.textContent = label
        door.append(words)
        return door
      })
      panel.before(...doors)
      if (cameThroughDoor) doors[0]?.focus() // the button that was pressed is gone
      title.textContent = name
      canvas.setAttribute("aria-label", `Penguins inside the ${name}`)
    },
    /**
     * Makes the doorway itself the button: `size` is how wide it looks on the page, around a point of the page. If the
     * doorway is out of view, behind the panel or too close to another door, the button is a small marker as near as it
     * can be.
     */
    placeDoor(i: number, x: number, y: number, size: number) {
      const door = doors[i]!
      const { width, height, panelRight, panelBottom } = measurePage()
      const half = clamp(size, DOORWAY_SIZES.smallest, DOORWAY_SIZES.largest) / 2
      const left = clamp(x, half, width - half)
      const top = clamp(y, half, height - half)
      const isBesidePanel = left - half > panelRight + DOOR_MARGIN
      const isBehindPanel = !isBesidePanel && top - half < panelBottom + DOOR_MARGIN
      const isCrowded = placed
        .slice(0, i)
        .some(
          (other) =>
            Math.abs(left - other.x) < half + other.halfWidth && Math.abs(top - other.y) < half + other.halfHeight,
        )
      const isOnDoorway = Math.hypot(left - x, top - y) < half / 2 && !isBehindPanel && !isCrowded
      // A game's spot isn't needed when it can't be on its table or machine: the panel has the game's button.
      door.hidden = !isOnDoorway && door.classList.contains("in-panel")
      if (door.hidden && door === document.activeElement) back.focus() // rather than nowhere
      if (door.hidden) {
        placed[i] = { x: -Infinity, y: -Infinity, halfWidth: 0, halfHeight: 0 } // in nobody's way
        return
      }
      // The name shows beside the edge of the page it is near, rather than past it.
      door.classList.toggle("name-start", left < NAME_ROOM.side)
      door.classList.toggle("name-end", left > width - NAME_ROOM.side)
      const roomAbove = top - half - (isBesidePanel ? 0 : panelBottom)
      door.classList.toggle("name-below", roomAbove < NAME_ROOM.above) // not off the page, nor under the panel
      door.classList.toggle("off-doorway", !isOnDoorway)
      door.style.width = door.style.height = isOnDoorway ? `${2 * half}px` : ""
      if (isOnDoorway) placed[i] = { x: left, y: top, halfWidth: half, halfHeight: half }
      else placed[i] = placeName(i, x, y)
      door.style.transform = `translate(${placed[i]!.x}px, ${placed[i]!.y}px) translate(-50%, -50%)`
    },
    /** Tells the player how loading is going. An empty text removes the line. */
    showStatus(text: string) {
      status.textContent = text
      status.hidden = text === ""
      forget() // the panel may have changed size
    },
    /** Shows a thought bubble with its bottom at a point of the page, or hides it when there is no text. */
    showBubble(i: number, text: string | undefined, x = 0, y = 0) {
      let bubble = bubbles[i]
      if (!bubble) {
        if (!text) return
        bubble = bubbles[i] = document.createElement("span")
        bubble.className = "bubble"
        bubble.setAttribute("aria-hidden", "true")
        canvas.after(bubble) // under the panel
      }
      bubble.hidden = !text
      if (!text) return
      if (bubble.textContent !== text) bubble.textContent = text
      bubble.style.transform = `translate(${x}px, ${y}px) translate(-50%, -100%)`
    },
  }
}
