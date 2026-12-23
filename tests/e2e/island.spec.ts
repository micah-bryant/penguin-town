import type { Page } from "@playwright/test"
import { START_VIEW } from "../../src/render/scene"
import { SUN } from "../../src/render/shadows"
import { catalogEntry } from "../../src/sim/catalog"
import { TOWN } from "../../src/sim/town"
import { expect, test, waitForGame } from "./fixtures"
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

/** Leaves the drawing itself out, for tests of how often something is drawn. */
const drawNothing = (page: Page) =>
  page.addInitScript(() => {
    for (const name of ["drawArrays", "drawElements", "drawArraysInstanced", "drawElementsInstanced"])
      Object.assign(WebGL2RenderingContext.prototype, { [name]: () => {} })
  })

test("with reduced motion, ?stats shows a still island drawn only now and then", async ({ page }) => {
  // The page's own clock goes on only as told, so how fast this machine is makes no difference.
  await page.clock.install({ time: "2026-12-20T12:00:00" })
  await drawNothing(page)
  const stats = page.locator(".stats")
  await page.goto("?stats") // the tests run with reduced motion
  await page.clock.pauseAt("2026-12-20T13:00:00")
  await page.clock.runFor(2000)
  await expect(stats).toHaveText(/^0 fps .* draw calls/)
  await page.clock.resume()
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await page.reload()
  await page.clock.pauseAt("2026-12-20T15:00:00")
  await page.clock.runFor(1500)
  await expect(stats).toHaveText(/^6\d fps/) // as often as the screen shows a picture
})

test("behind an open game, the island is drawn only ten times a second", async ({ page }) => {
  await page.clock.install({ time: "2026-12-20T12:00:00" })
  await drawNothing(page)
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await page.goto("?stats#game=chess&join=nothing") // the game opens at once, as from another phone's invitation
  await expect(page.locator("dialog.table-game[open]")).toBeVisible()
  await page.clock.pauseAt("2026-12-20T13:00:00")
  await page.clock.runFor(1500)
  await expect(page.locator(".stats")).toHaveText(/^(9|10) fps/)
})

/** How bright a small patch of the page is, from 0 to 255. */
async function brightness(page: Page, [x, y]: [number, number]) {
  const picture = await page.screenshot({ clip: { x: Math.round(x) - 1, y: Math.round(y) - 1, width: 3, height: 3 } })
  return page.evaluate(async (base64) => {
    const bytes = Uint8Array.from(atob(base64), (character) => character.charCodeAt(0))
    const context = new OffscreenCanvas(3, 3).getContext("2d")!
    context.drawImage(await createImageBitmap(new Blob([bytes])), 0, 0)
    const { data } = context.getImageData(0, 0, 3, 3)
    return data.reduce((sum, value, i) => (i % 4 === 3 ? sum : sum + value), 0) / 27
  }, picture.toString("base64"))
}

test("the snow is darker in the Lighthouse's shadow, and bright on its sunny side", async ({ page }) => {
  await page.addInitScript(() => {
    let draws = 0
    // Close to 0.9, which puts no penguins there. Never the same twice, as Three.js makes the ids of materials from them.
    Math.random = () => 0.9 + (++draws % 9973) / 1e6
  })
  await page.goto("")
  const { x, z, size } = TOWN.find(({ type }) => type === "lighthouse")!
  /** Where the shadow of a point so high over the middle of the Lighthouse's model falls. */
  const shadowOf = (up: number) => onScreen(page, x - (SUN[0] / SUN[1]) * up * size, z - (SUN[2] / SUN[1]) * up * size)
  const [shaded, sunny] = [await brightness(page, shadowOf(2.5)), await brightness(page, shadowOf(-1.5))]
  expect(sunny).toBeGreaterThan(200)
  expect(shaded).toBeLessThan(sunny * 0.85)
})

test("explains the problem when WebGL is missing", async ({ context }) => {
  const page = await context.newPage() // not the usual page, which fails on any error
  await page.addInitScript(() => {
    HTMLCanvasElement.prototype.getContext = () => null
  })
  await page.goto("")
  await expect(page.getByRole("alert")).toContainText("WebGL")
})

test("tries again when a model doesn't download at first", async ({ context }) => {
  const page = await context.newPage() // not the usual page, which fails on any error
  let tries = 0
  await page.route("**/dojo-*.glb", (route) => (++tries === 1 ? route.abort() : route.continue()))
  await page.goto("?christmas=off")
  await waitForGame(page)
  expect(tries).toBe(2)
})

test("explains the problem when a model doesn't download", async ({ context }) => {
  const page = await context.newPage() // not the usual page, which fails on any error
  await page.route("**/dojo*.glb", (route) => route.abort())
  await page.goto("?christmas=off")
  await expect(page.getByRole("alert")).toContainText("Check your connection")
})
