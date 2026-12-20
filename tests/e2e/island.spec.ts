import type { Page } from "@playwright/test"
import { expect, test } from "./fixtures"

/** A picture of the island once the camera has stopped moving. */
async function settledView(page: Page, name: string, timeout = 5_000): Promise<Buffer> {
  const take = () => page.locator("#view").screenshot({ path: `test-results/island-${name}.png` })
  let shot = await take()
  await expect
    .poll(
      async () => {
        const previous = shot
        shot = await take()
        return shot.equals(previous)
      },
      { timeout },
    )
    .toBe(true)
  return shot
}

test("zooms, pans and rotates without going underground", async ({ page }) => {
  await page.goto("")
  const start = await settledView(page, "start")

  await page.mouse.move(640, 360)
  await page.mouse.wheel(0, -600)
  const zoomed = await settledView(page, "zoomed")
  expect(zoomed.equals(start)).toBe(false)

  await page.mouse.down()
  await page.mouse.move(400, 300, { steps: 5 })
  await page.mouse.up()
  const panned = await settledView(page, "panned")
  expect(panned.equals(zoomed)).toBe(false)

  // Drag far past the limit, then further: the camera stops above the ground.
  const tilt = async (name: string) => {
    await page.mouse.move(640, 600)
    await page.mouse.down({ button: "right" })
    await page.mouse.move(640, 10, { steps: 5 })
    await page.mouse.up({ button: "right" })
    return settledView(page, name)
  }
  const lowest = await tilt("lowest")
  expect(lowest.equals(panned)).toBe(false)
  expect((await tilt("lowest-again")).equals(lowest)).toBe(true)
})

test("arrow keys pan, but Alt+arrow is left to the browser", async ({ page }) => {
  await page.goto("")
  const start = await settledView(page, "keys-start")
  await page.keyboard.press("Alt+ArrowUp")
  expect((await settledView(page, "keys-alt")).equals(start)).toBe(true)
  await page.keyboard.press("ArrowUp")
  expect((await settledView(page, "keys-pan")).equals(start)).toBe(false)
})

test("the camera glides to a stop when motion is allowed", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "no-preference" })
  await page.goto("")
  const start = await settledView(page, "glide-start")
  await page.keyboard.press("ArrowUp")
  // Gliding is per frame, and software rendering draws few of them.
  expect((await settledView(page, "glide-end", 40_000)).equals(start)).toBe(false)
})

test("?stats shows drawing speed", async ({ page }) => {
  await page.goto("?stats")
  await expect(page.locator(".stats")).toContainText("draw calls")
})

test("explains the problem when WebGL is missing", async ({ browser }) => {
  const page = await browser.newPage()
  await page.addInitScript(() => {
    HTMLCanvasElement.prototype.getContext = () => null
  })
  await page.goto("/penguin-tycoon/")
  await expect(page.getByRole("alert")).toContainText("WebGL")
  await page.close()
})

test("explains the problem when a model doesn't download", async ({ browser }) => {
  const page = await browser.newPage()
  await page.route("**/dojo*.glb", (route) => route.abort())
  await page.goto("/penguin-tycoon/")
  await expect(page.getByRole("alert")).toContainText("Check your connection")
  await page.close()
})
