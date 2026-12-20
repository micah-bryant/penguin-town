import { PerspectiveCamera, Vector3 } from "three"
import { START_VIEW } from "../../src/render/scene"
import { GRID_SIZE } from "../../src/sim/grid"

const VIEWPORT = { width: 1280, height: 720 } // same as playwright.config.ts

const camera = new PerspectiveCamera(START_VIEW.fov, VIEWPORT.width / VIEWPORT.height, START_VIEW.near, START_VIEW.far)
camera.position.set(...START_VIEW.position)
camera.lookAt(...START_VIEW.target)
camera.updateMatrixWorld()

/** Screen position of the middle of a tile, as long as the camera hasn't moved. */
export function onScreen(x: number, z: number): [number, number] {
  const point = new Vector3(x + 0.5 - GRID_SIZE / 2, 0, z + 0.5 - GRID_SIZE / 2).project(camera)
  return [((point.x + 1) / 2) * VIEWPORT.width, ((1 - point.y) / 2) * VIEWPORT.height]
}
