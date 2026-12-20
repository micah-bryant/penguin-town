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
  const igloo = { type: "igloo", x: 20, z: 20, rotation: 0, level: 1 }
  await storeIsland(page, JSON.stringify({ version: 2, coins: 0, objects: [igloo] }))
  await page.goto("")
  const start = await settledView(page, "tilt-start")
  await page.mouse.move(640, 600)
  await page.mouse.down({ button: "right" })
  await page.mouse.move(640, 10, { steps: 5 }) // far past the limit
  await page.mouse.up({ button: "right" })
  await settledView(page, "lowest", start)
  // The igloo is only here on the screen if the camera stopped 76 degrees from straight up.
  const [, up, back] = START_VIEW.position
  const distance = Math.hypot(up, back)
  const limit = (76 * Math.PI) / 180
  const lowest = [0, distance * Math.cos(limit), distance * Math.sin(limit)] as const
  await page.mouse.click(...onScreen(page, 20.5, 20.5, 0.5, lowest))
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

test("?stats shows drawing speed", async ({ page }) => {
  await page.goto("?stats")
  await expect(page.locator(".stats")).toContainText("draw calls")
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
