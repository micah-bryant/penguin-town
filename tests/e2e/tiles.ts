import type { Page } from "@playwright/test"
import { PerspectiveCamera, Vector3 } from "three"
import { START_VIEW } from "../../src/render/scene"
import type { ThingType } from "../../src/sim/catalog"
import type { Thing } from "../../src/sim/layout"
import { isOpen, TOWN } from "../../src/sim/town"
import { settledPicture } from "./parts"

/** Where the camera is and what it looks at, on the island. */
interface Camera {
  position: readonly [x: number, up: number, z: number]
  target: readonly [x: number, up: number, z: number]
}

/** Where a point on the island is on the screen. Pass the camera if it has moved. */
export function onScreen(page: Page, x: number, z: number, up = 0, camera: Camera = START_VIEW): [number, number] {
  const { width, height } = page.viewportSize()!
  const seen = new PerspectiveCamera(START_VIEW.fov, width / height, START_VIEW.near, START_VIEW.far)
  seen.position.set(...camera.position)
  seen.lookAt(...camera.target)
  seen.updateMatrixWorld()
  const point = new Vector3(x, up, z).project(seen)
  return [((point.x + 1) / 2) * width, ((1 - point.y) / 2) * height]
}

/** The one that stands on the island, wherever that is now. */
export const standing = (type: ThingType): Thing => TOWN.find((thing) => thing.type === type)!

/** Where a point of something's model is on the island, given as in its Blender script: to its right, and to its back. */
export function onThing({ x, z, turn, size }: Thing, right: number, back: number): [x: number, z: number] {
  const angle = (turn * Math.PI) / 180
  const [sin, cos] = [Math.sin(angle) * size, Math.cos(angle) * size]
  return [x + right * cos - back * sin, z - right * sin - back * cos]
}

/**
 * Drags the ground at a point of something, given as for `onThing`, to the middle of the view, goes around to its
 * front, and then as close as the camera can. So it looks the same whichever way it is turned. Returns where the camera
 * is then, which is exact to a few pixels.
 */
export async function goToFrontOf(page: Page, thing: Thing, right: number, back: number): Promise<Camera> {
  const [x, z] = onThing(thing, right, back)
  const { width, height } = page.viewportSize()!
  const drag = async (button: "left" | "right", from: [number, number], to: [number, number]) => {
    await page.mouse.move(...from)
    await page.mouse.down({ button })
    await page.mouse.move(...to, { steps: 10 })
    await page.mouse.up({ button })
  }
  const middle: [number, number] = [width / 2, height / 2]
  await drag("left", onScreen(page, x, z), middle)
  // Dragging across the whole height of the view goes around once.
  await drag("right", middle, [width / 2 - (thing.turn / 360) * height, height / 2])
  const shown = () => page.locator("#view").screenshot()
  const before = await settledPicture(shown)
  await page.mouse.wheel(0, -5000) // as close as it goes
  await settledPicture(shown, before) // the wheel doesn't wait for the page
  const [, up, south] = START_VIEW.position
  const [, , target] = START_VIEW.target
  const nearer = 8 / Math.hypot(up, south - target)
  const [cameraX, cameraZ] = onThing({ ...thing, x, z, size: 1 }, 0, -(south - target) * nearer)
  return { position: [cameraX, up * nearer, cameraZ], target: [x, 0, z] }
}

/** The nearest open snow in front of something, seen from the south. */
export function snowBefore({ x, z }: Thing): [x: number, z: number] {
  let south = Math.round(z)
  while (!isOpen(Math.round(x), south)) south++
  return [Math.round(x), south]
}
