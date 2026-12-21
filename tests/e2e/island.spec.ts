import type { Page } from "@playwright/test"
import { START_VIEW } from "../../src/render/scene"
import { expect, test } from "./fixtures"
import { selected, settledPicture, storeIsland } from "./parts"
import { onScreen } from "./tiles"

const settledView = (page: Page, name: string, before?: Buffer) =>
  settledPicture(() => page.locator("#view").screenshot({ path: `test-results/island-${name}.png` }), before)

test("zooms and pans", async ({ page }) => {
  await page.goto("")
  const start = await settledView(page, "start")
  await page.mouse.move(640, 360)
  await page.mouse.wheel(0, -600)
  const zoomed = await settledView(page, "zoomed", start)
  await page.mouse.down()
  await page.mouse.move(400, 300, { steps: 5 })
  await page.mouse.up()
  await settledView(page, "panned", zoomed)
})

test("the camera tilts, but stops above the ground", async ({ page }) => {
  await storeIsland(page, [{ type: "igloo", x: 27, z: 27, rotation: 0 }])
  await page.goto("")
  const start = await settledView(page, "tilt-start")
  await page.mouse.move(640, 600)
  await page.mouse.down({ button: "right" })
  await page.mouse.move(640, 10, { steps: 5 }) // far past the limit
  await page.mouse.up({ button: "right" })
  await settledView(page, "lowest", start)
  // The igloo is only here on the screen if the camera stopped 76 degrees from straight up.
  const [, up, back] = START_VIEW.position
  const [, , middle] = START_VIEW.target
  const distance = Math.hypot(up, back - middle)
  const limit = (76 * Math.PI) / 180
  const lowest = [0, distance * Math.cos(limit), middle + distance * Math.sin(limit)] as const
  await page.mouse.click(...onScreen(page, 27.5, 27.5, 0.5, lowest))
  await expect(selected(page)).toContainText("Igloo")
})

test("arrow keys pan, but Alt+arrow is left to the browser", async ({ page }) => {
  await page.goto("")
  const start = await settledView(page, "keys-start")
  await page.keyboard.press("Alt+ArrowUp")
  expect((await settledView(page, "keys-alt")).equals(start)).toBe(true)
  await page.keyboard.press("ArrowUp")
  await settledView(page, "keys-pan", start)
})

test("with reduced motion, ?stats shows a still island drawn only a few times a second", async ({ page }) => {
  await page.goto("?stats") // the tests run with reduced motion
  const stats = page.locator(".stats")
  await expect(stats).toContainText("draw calls")
  await expect(stats).toHaveText(/^[1-5] fps/)
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await page.setViewportSize({ width: 320, height: 240 }) // small, so that even a busy test machine draws it quickly
  await page.reload()
  await expect(stats).toHaveText(/^([6-9]|\d{2,}) fps/) // drawn as often as it can be
})

test("explains the problem when WebGL is missing", async ({ context }) => {
  const page = await context.newPage() // not the usual page, which fails on any error
  await page.addInitScript(() => {
    HTMLCanvasElement.prototype.getContext = () => null
  })
  await page.goto("")
  await expect(page.getByRole("alert")).toContainText("WebGL")
})

test("explains the problem when a model doesn't download", async ({ context }) => {
  const page = await context.newPage() // not the usual page, which fails on any error
  await page.route("**/dojo*.glb", (route) => route.abort())
  await page.goto("")
  await expect(page.getByRole("alert")).toContainText("Check your connection")
})
