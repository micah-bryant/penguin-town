import type { Page } from "@playwright/test"
import { PerspectiveCamera, Vector3 } from "three"
import { START_VIEW } from "../../src/render/scene"
import { GRID_SIZE } from "../../src/sim/grid"

/** Screen position of the middle of a tile, or above it, as long as the camera hasn't moved. */
export function onScreen(page: Page, x: number, z: number, up = 0): [number, number] {
  const { width, height } = page.viewportSize()!
  const camera = new PerspectiveCamera(START_VIEW.fov, width / height, START_VIEW.near, START_VIEW.far)
  camera.position.set(...START_VIEW.position)
  camera.lookAt(...START_VIEW.target)
  camera.updateMatrixWorld()
  const point = new Vector3(x + 0.5 - GRID_SIZE / 2, up, z + 0.5 - GRID_SIZE / 2).project(camera)
  return [((point.x + 1) / 2) * width, ((1 - point.y) / 2) * height]
}
