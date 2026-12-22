import type { Page } from "@playwright/test"
import { START_VIEW } from "../../src/render/scene"
import { catalogEntry } from "../../src/sim/catalog"
import { TOWN } from "../../src/sim/town"
import { expect, test } from "./fixtures"
import { onScreen } from "./tiles"

/**
 * Opens the page and stops its clock, so that it only draws when `view` lets it go on. Else a machine without a graphics
 * chip would be drawing all the time, and each picture of the page would wait for that.
 */
async function open(page: Page) {
  await page.clock.install({ time: "2026-12-20T12:00:00" })
  await page.goto("")
  await page.clock.pauseAt("2026-12-20T13:00:00")
}

/** The island once the page has had time to draw what was done last. */
async function view(page: Page, name: string) {
  await page.clock.runFor(300)
  return page.locator("#view").screenshot({ path: `test-results/island-${name}.png` })
}

/** The same, waiting until it no longer looks as before, since a turn of the wheel can take a while to arrive. */
async function changedView(page: Page, name: string, before: Buffer) {
  let now = before
  await expect.poll(async () => (now = await view(page, name)).equals(before)).toBe(false)
  return now
}

test("zooms and pans", async ({ page }) => {
  await open(page)
  const start = await view(page, "start")
  await page.mouse.move(640, 360)
  await page.mouse.wheel(0, -600)
  const zoomed = await changedView(page, "zoomed", start)
  await page.mouse.down()
  await page.mouse.move(400, 300, { steps: 5 })
  await page.mouse.up()
  await changedView(page, "panned", zoomed)
})

test("the camera tilts, but stops above the ground", async ({ page }) => {
  await open(page)
  const start = await view(page, "tilt-start")
  await page.mouse.move(640, 600)
  await page.mouse.down({ button: "right" })
  await page.mouse.move(640, 10, { steps: 5 }) // far past the limit
  await page.mouse.up({ button: "right" })
  await changedView(page, "lowest", start)
  // The building nearest the viewer is only here on the screen if the camera stopped 76 degrees from straight up.
  const [, up, back] = START_VIEW.position
  const [, , middle] = START_VIEW.target
  const distance = Math.hypot(up, back - middle)
  const limit = (76 * Math.PI) / 180
  const lowest = [0, distance * Math.cos(limit), middle + distance * Math.sin(limit)] as const
  const nearest = TOWN.filter(({ type }) => catalogEntry(type).kind === "building").toSorted((a, b) => b.z - a.z)[0]!
  await page.mouse.move(...onScreen(page, nearest.x, nearest.z, 0.5, { ...START_VIEW, position: lowest }))
  await page.clock.runFor(300) // it looks what the mouse is over with the next picture
  await expect(page.locator("#view")).toHaveAttribute("title", catalogEntry(nearest.type).name)
})

test("arrow keys pan, but Alt+arrow is left to the browser", async ({ page }) => {
  await open(page)
  const start = await view(page, "keys-start")
  await page.keyboard.press("Alt+ArrowUp")
  expect((await view(page, "keys-alt")).equals(start)).toBe(true)
  await page.keyboard.press("ArrowUp")
  await changedView(page, "keys-pan", start)
})

test("with reduced motion, ?stats shows a still island drawn only a few times a second", async ({ page }) => {
  // The page's own clock goes on only as told, so how fast this machine is makes no difference. What is drawn doesn't
  // matter here, only how often, so the drawing itself is left out.
  await page.clock.install({ time: "2026-12-20T12:00:00" })
  await page.addInitScript(() => {
    for (const name of ["drawArrays", "drawElements", "drawArraysInstanced", "drawElementsInstanced"])
      Object.assign(WebGL2RenderingContext.prototype, { [name]: () => {} })
  })
  const stats = page.locator(".stats")
  await page.goto("?stats") // the tests run with reduced motion
  await page.clock.pauseAt("2026-12-20T13:00:00")
  await page.clock.runFor(2000)
  await expect(stats).toHaveText(/^4 fps .* draw calls/)
  await page.clock.resume()
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await page.reload()
  await page.clock.pauseAt("2026-12-20T15:00:00")
  await page.clock.runFor(1500)
  await expect(stats).toHaveText(/^6\d fps/) // as often as the screen shows a picture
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
