import { expect, test } from "./fixtures"

test("shows the island and lets you move the camera", async ({ page }) => {
  await page.goto("?stats")
  await expect(page.locator(".stats")).toContainText("draw calls")
  const canvas = page.locator("#view")
  const views = [await canvas.screenshot({ path: "test-results/island-start.png" })]

  const differentView = async (name: string) => {
    let shot = views[0]!
    await expect
      .poll(async () => {
        shot = await canvas.screenshot({ path: `test-results/island-${name}.png` })
        return views.some((earlier) => earlier.equals(shot))
      })
      .toBe(false)
    views.push(shot)
  }

  await page.mouse.move(640, 360)
  await page.mouse.wheel(0, -600)
  await differentView("zoomed")

  await page.mouse.down()
  await page.mouse.move(400, 300, { steps: 5 })
  await page.mouse.up()
  await differentView("panned")

  // Drag far past the limit: the camera must stay above the ground.
  await page.mouse.move(640, 200)
  await page.mouse.down({ button: "right" })
  await page.mouse.move(900, -2000, { steps: 10 })
  await page.mouse.up({ button: "right" })
  await differentView("rotated")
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
